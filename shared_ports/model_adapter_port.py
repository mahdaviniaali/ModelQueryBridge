"""
Port (Interface) definitions for Model Adapters

This module defines the Port (interface) for model adapters following Hexagonal Architecture.
Ports define contracts that adapters must implement, allowing the application core to be
independent of specific implementations.

See ARCHITECTURE.md for detailed architecture documentation.
"""
from abc import ABC, abstractmethod
from typing import Dict, Optional, Any


class ModelAdapterPort(ABC):
    """
    Port (Interface) for model adapters.
    
    This interface defines the contract that all model adapters must implement.
    It provides a standardized way to interact with models across the application,
    following the Hexagonal Architecture pattern (Ports & Adapters).
    
    **Purpose**: 
        - Define contract for data access operations
        - Enable dependency inversion (depend on abstractions, not concretions)
        - Allow multiple implementations (Django ORM, SQLAlchemy, etc.)
        - Facilitate testing with mock implementations
    
    **Implementation Status**:
        - ✅ `get_data()`: Fully implemented in SpecificModelAdapter
        - ✅ `get_model()`: Fully implemented in SpecificModelAdapter
        - ⚠️ `create_model()`: Not implemented (stub)
        - ⚠️ `update_model()`: Not implemented (stub)
        - ⚠️ `delete_model()`: Not implemented (stub)
    
    **Example**:
        ```python
        # Define adapter that implements this port
        class MyAdapter(ModelAdapterPort):
            def get_data(self, filters=None):
                # Implementation here
                pass
        
        # Use adapter through port interface
        adapter: ModelAdapterPort = MyAdapter()
        data = adapter.get_data(filters={"status": "active"})
        ```
    
    **See Also**:
        - ARCHITECTURE.md: Architecture documentation
        - EXAMPLES.md: Usage examples
        - COMPARISON.md: Comparison with Django ORM
    """
    
    @abstractmethod
    def get_data(self, filters: Optional[Dict[str, Any]] = None) -> Any:
        """
        Retrieve data with applied options and filters.
        
        This method should return an optimized QuerySet (or similar) with query
        optimizations applied (select_related, prefetch_related, field selection).
        
        Args:
            filters: Optional dictionary of filters to apply.
                    Keys should be field names or lookup expressions (e.g., "user__id").
                    Examples:
                        - {"status": "published"}
                        - {"user__id": 5, "is_active": True}
                        - {"category__slug": "electronics"}
                    If None, returns all records.
        
        Returns:
            QuerySet or similar lazy-evaluated collection optimized with:
            - Applied options (fields, exclude, related)
            - Applied filters
            - Query optimizations (select_related, prefetch_related)
            The result is lazy and won't execute until evaluated.
        
        Raises:
            InvalidFilterFieldError: If a filter field doesn't exist in the model.
            ModelNotFoundError: If model is not registered in Config.
            InvalidOptionsError: If options are invalid.
        
        Example:
            ```python
            # Get all records
            all_data = adapter.get_data()
            
            # Get filtered records
            filtered = adapter.get_data(filters={"status": "published"})
            
            # Use lookup expressions
            user_data = adapter.get_data(filters={"user__id": 5})
            
            # Multiple filters
            complex_filter = adapter.get_data(filters={
                "status": "published",
                "is_active": True,
                "user__is_active": True
            })
            ```
        
        Note:
            This is the only fully implemented method in the current version.
            Other CRUD operations (create, update, delete) are not yet implemented.
        """
        pass
    
    @abstractmethod
    def get_model(self, model_name: str) -> Any:
        """
        Get a model class by name.
        
        This method retrieves a Django model class from the registry.
        The model must be registered in Config before it can be retrieved.
        
        Args:
            model_name: Name of the model class to retrieve (e.g., "RFQ", "User").
        
        Returns:
            Model class (subclass of django.db.models.Model).
        
        Raises:
            ModelNotFoundError: If model is not registered in Config.
            KeyError: If app or model not found in registry.
        
        Example:
            ```python
            # Get model class
            RFQ = adapter.get_model("RFQ")
            
            # Use model class
            rfqs = RFQ.objects.all()
            ```
        
        Note:
            This method is fully implemented in SpecificModelAdapter.
        """
        pass
    
    @abstractmethod
    def create_model(self, model_name: str) -> Any:
        """
        Create a new model instance.
        
        **⚠️ Not Implemented**: This method is a stub and not yet implemented.
        
        Args:
            model_name: Name of the model to create.
        
        Returns:
            Created model instance.
        
        Raises:
            NotImplementedError: This method is not yet implemented.
        
        Note:
            This method is planned for future versions. For now, use Django ORM
            directly for create operations:
            
            ```python
            # Current workaround
            RFQ = adapter.get_model("RFQ")
            rfq = RFQ.objects.create(title="New RFQ", status="draft")
            ```
        
        See Also:
            CHANGELOG.md: Future plans for CRUD operations
        """
        pass
    
    @abstractmethod
    def update_model(self, model_name: str) -> Any:
        """
        Update an existing model instance.
        
        **⚠️ Not Implemented**: This method is a stub and not yet implemented.
        
        Args:
            model_name: Name of the model to update.
        
        Returns:
            Updated model instance.
        
        Raises:
            NotImplementedError: This method is not yet implemented.
        
        Note:
            This method is planned for future versions. For now, use Django ORM
            directly for update operations:
            
            ```python
            # Current workaround
            rfq = RFQ.objects.get(id=1)
            rfq.status = "published"
            rfq.save()
            ```
        
        See Also:
            CHANGELOG.md: Future plans for CRUD operations
        """
        pass
    
    @abstractmethod
    def delete_model(self, model_name: str) -> Any:
        """
        Delete a model instance.
        
        **⚠️ Not Implemented**: This method is a stub and not yet implemented.
        
        Args:
            model_name: Name of the model to delete.
        
        Returns:
            Deletion result (may vary by implementation).
        
        Raises:
            NotImplementedError: This method is not yet implemented.
        
        Note:
            This method is planned for future versions. For now, use Django ORM
            directly for delete operations:
            
            ```python
            # Current workaround
            rfq = RFQ.objects.get(id=1)
            rfq.delete()
            ```
        
        See Also:
            CHANGELOG.md: Future plans for CRUD operations
        """
        pass

