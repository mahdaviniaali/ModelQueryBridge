"""
SpecificModelAdapter for optimized model queries
"""
import logging
from typing import Dict, Optional, Any, Type
from django.db import models
from django.db.models import QuerySet

from core_shared.infrastructure.repositories.model_adapter_repo import ModelAdapterRepo
from core_shared.dependencies.model_conf import Config
from core_shared.infrastructure.adapters.options import OptionsManager
from core_shared.infrastructure.query_set.set_query_set import OptionsQuerySetManager
from core_shared.infrastructure.exceptions import (
    InvalidFilterFieldError,
    ModelNotFoundError,
    InvalidOptionsError,
)

logger = logging.getLogger(__name__)


class SpecificModelAdapter(ModelAdapterRepo):
    """
    Adapter for working with a specific model with query optimization.
    
    This adapter is designed for a specific model and uses OptionsManager to
    optimize queries. You can select/exclude fields and efficiently load
    related models through options.
    
    Features:
        - Automatic select_related for ForeignKey relationships
        - Automatic prefetch_related for ManyToMany and reverse relationships
        - Field selection and exclusion
        - Filter support
        - No N+1 query problems
    
    Example:
        adapter = SpecificModelAdapter(
            app_name="rfq",
            model_name="RFQ",
            options={
                "fields": ["id", "title", "status"],
                "exclude": ["deleted_at"],
                "related": {
                    "user": {
                        "fields": ["id", "phone_number", "full_name"]
                    },
                    "items": {
                        "fields": ["id", "material_type", "quantity"]
                    }
                }
            }
        )
        
        # Get all records
        all_data = adapter.get_data()
        
        # Get filtered records
        filtered_data = adapter.get_data(filters={"status": "published"})
    """
    
    def __init__(
        self,
        app_name: str,
        model_name: str,
        options: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Initialize SpecificModelAdapter.
        
        Args:
            app_name: Name of the Django app
            model_name: Name of the model
            options: Dictionary of options (fields, exclude, related)
        """
        self.app_name: str = app_name
        self.model_name: str = model_name
        
        # Validate and create options
        try:
            self.options: OptionsManager = (
                OptionsManager.from_dict(options) if options else OptionsManager()
            )
        except Exception as e:
            logger.error(f"Error creating OptionsManager: {e}")
            raise InvalidOptionsError(f"Invalid options provided: {e}", options)
        
        # Get model from registry
        try:
            self.model: Type[models.Model] = Config.get_model(app_name, model_name)
        except KeyError:
            logger.error(f"Model '{model_name}' not found in app '{app_name}'")
            raise ModelNotFoundError(app_name, model_name)
        
        logger.debug(
            f"Initialized SpecificModelAdapter: app={app_name}, "
            f"model={model_name}, fields={len(self.options.fields)}, "
            f"related={len(self.options.related)}"
        )
    
    def get_data(self, filters: Optional[Dict[str, Any]] = None) -> QuerySet:
        """
        Retrieve data with applied options and filters.
        
        This method applies the configured options (fields, exclude, related) and
        optional filters to return an optimized QuerySet. The QuerySet is automatically
        optimized with select_related and prefetch_related to prevent N+1 problems.
        
        Args:
            filters: Optional dictionary of filters to apply.
                    Keys should be field names or lookup expressions (e.g., "user__id").
                    If None, returns all records.
        
        Returns:
            Optimized QuerySet with options and filters applied.
            The QuerySet is lazy and won't execute until evaluated.
        
        Raises:
            InvalidFilterFieldError: If a filter field doesn't exist in the model.
            ModelNotFoundError: If model is not registered in Config.
        
        Example:
            ```python
            # Get all records
            all_rfqs = adapter.get_data()
            
            # Get filtered records
            published_rfqs = adapter.get_data(filters={"status": "published"})
            
            # Get specific record
            rfq = adapter.get_data(filters={"id": 1}).first()
            
            # Use lookup expressions
            user_rfqs = adapter.get_data(filters={"user__id": 5})
            
            # Multiple filters
            filtered = adapter.get_data(filters={
                "status": "published",
                "is_active": True,
                "user__id": 1
            })
            ```
        """
        # Apply options
        manager = OptionsQuerySetManager()
        manager.model = self.model
        qs = manager.with_options(self.options)
        
        # Apply filters
        if filters:
            logger.debug(f"Applying filters: {filters}")
            self._validate_filters(filters)
            qs = qs.filter(**filters)
        
        logger.debug(f"QuerySet created with {len(self.options.fields)} fields, "
                    f"{len(self.options.related)} related models")
        return qs
    
    def _validate_filters(self, filters: Dict[str, Any]) -> None:
        """
        Validate filter fields against model fields.
        
        This method ensures that all filter keys correspond to valid model fields
        or valid lookup expressions (e.g., "user__id"). This prevents runtime
        errors and provides early feedback.
        
        Args:
            filters: Dictionary of filters to validate.
                    Keys should be field names or lookup expressions.
                    Example: {"status": "published", "user__id": 5}
        
        Raises:
            InvalidFilterFieldError: If a filter field doesn't exist in the model
                                     or is not a valid lookup expression.
                                     The error includes the invalid field name,
                                     model name, and list of valid fields.
        
        Example:
            ```python
            # Valid filters
            adapter._validate_filters({"status": "published"})  # OK
            adapter._validate_filters({"user__id": 5})  # OK (lookup expression)
            
            # Invalid filter
            adapter._validate_filters({"invalid_field": "value"})  # Raises InvalidFilterFieldError
            ```
        
        Note:
            - Direct field names are checked against model._meta.get_fields()
            - Lookup expressions (with "__") are validated by checking the base field
            - This validation happens before query execution, providing early error detection
        """
        model_fields = {f.name for f in self.model._meta.get_fields()}
        
        for field_name in filters.keys():
            # Check direct fields
            if field_name in model_fields:
                continue
            
            # Check lookup expressions (e.g., user__id)
            base_field = field_name.split('__')[0]
            if base_field not in model_fields:
                logger.error(f"Invalid filter field: {field_name} in model {self.model.__name__}")
                raise InvalidFilterFieldError(
                    field_name=field_name,
                    model_name=self.model.__name__,
                    valid_fields=list(model_fields)
                )
        
        logger.debug(f"Filters validated successfully: {list(filters.keys())}")

    def get_model(self, model_name: str) -> Type[models.Model]:
        """
        Get a model class by name from the Config registry.
        
        This method retrieves a Django model class that was previously registered
        in the Config registry. The model must be registered before it can be retrieved.
        
        Args:
            model_name: Name of the model class to retrieve (e.g., "RFQ", "User").
                      This should match the model's __name__ attribute.
        
        Returns:
            Model class (subclass of django.db.models.Model).
            The returned class can be used like any Django model class.
        
        Raises:
            ModelNotFoundError: If the model is not registered in Config for this app.
            KeyError: If the app or model is not found in the registry.
        
        Example:
            ```python
            # Get model class
            RFQ = adapter.get_model("RFQ")
            
            # Use model class directly
            rfqs = RFQ.objects.all()
            rfq = RFQ.objects.get(id=1)
            
            # Or use in adapter's own methods
            model = adapter.get_model("RFQItem")
            ```
        
        Note:
            - Models must be registered in Config before use
            - Registration typically happens in AppConfig.ready()
            - This method uses the adapter's app_name to look up the model
            - See Config.register() for model registration
        
        See Also:
            - Config.get_model(): The underlying method used
            - Config.register(): How to register models
            - ARCHITECTURE.md: Architecture documentation
        """
        return Config.get_model(self.app_name, model_name)
    
    def create_model(self, model_name: str) -> Any:
        """
        Create a new model instance.
        
        Args:
            model_name: Name of the model to create
        
        Returns:
            Created model instance
        
        Note:
            Not implemented yet
        """
        pass
    
    def update_model(self, model_name: str) -> Any:
        """
        Update an existing model instance.
        
        Args:
            model_name: Name of the model to update
        
        Returns:
            Updated model instance
        
        Note:
            Not implemented yet
        """
        pass
    
    def delete_model(self, model_name: str) -> Any:
        """
        Delete a model instance.
        
        Args:
            model_name: Name of the model to delete
        
        Returns:
            Deletion result
        
        Note:
            Not implemented yet
        """
        pass




