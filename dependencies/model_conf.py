import logging
from typing import Dict, List, Type, Optional, Any
from django.db import models

class Config:
    """
    Central registry for Django models.
    
    This class provides a centralized, type-safe way to register and retrieve Django
    models across the application. It follows the Singleton pattern and should be
    used only through class methods.
    
    **Purpose**:
        - Centralized model registration
        - Type-safe model retrieval
        - App-based organization
        - Dependency management
    
    **Registration**:
        Models should be registered in their AppConfig.ready() method. This ensures
        models are available when the application starts.
    
    **Example - Registration**:
        ```python
        # In your app's apps.py
        from django.apps import AppConfig
        from core_shared.dependencies import Config
        
        class MyAppConfig(AppConfig):
            name = 'my_app'
            
            def ready(self):
                from .models import MyModel, AnotherModel
                # Register all models for this app
                Config.register(self.name, [MyModel, AnotherModel])
        ```
    
    **Example - Retrieval**:
        ```python
        from core_shared.dependencies import Config
        
        # Get a specific model
        MyModel = Config.get_model("my_app", "MyModel")
        
        # Get all models for an app
        all_models = Config.get_app_models("my_app")
        
        # Get specific models
        selected = Config.get_app_models("my_app", ["MyModel", "AnotherModel"])
        ```
    
    **Usage in Adapters**:
        ```python
        # Adapters use Config to retrieve models
        from core_shared.dependencies import Config
        
        model = Config.get_model(app_name="rfq", model_name="RFQ")
        ```
    
    **Important Notes**:
        - This is a singleton class. Do not instantiate it.
        - Models must be registered before they can be retrieved.
        - Registration typically happens in AppConfig.ready().
        - The registry is app-based (models organized by app name).
    
    **Limitations**:
        - Manual registration required (no auto-discovery)
        - Models must be registered at startup
        - No support for dynamic model registration
    
    **See Also**:
        - ARCHITECTURE.md: Architecture documentation
        - EXAMPLES.md: Usage examples
        - CHANGELOG.md: Future plans for auto-discovery
    """
    _models: Dict[str, Dict[str, Type[models.Model]]] = {}
    
    def __init__(self, value: Optional[Any] = None) -> None:
        """
        Prevent instantiation.
        
        This class should not be instantiated. Use class methods directly.
        """
        logging.warning("You don't need to create an object of this class.")
       
    @classmethod
    def register(cls, app_name: str, models_list: List[Type[models.Model]]) -> None:
        """
        Register models for an app.
        
        This method should be called in the AppConfig.ready() method of each app
        to register all models in the central registry.
        
        Args:
            app_name: Name of the Django app (usually self.name from AppConfig)
            models_list: List of model classes to register
        
        Raises:
            Exception: If registration fails
        
        Example:
            In your app's apps.py:
            ```python
            from django.apps import AppConfig
            from core_shared.dependencies import Config
            
            class MyAppConfig(AppConfig):
                name = 'my_app'
                
                def ready(self):
                    from .models import MyModel, AnotherModel
                    Config.register(self.name, [MyModel, AnotherModel])
            ```
        """
        try:
            # Initialize app_name dictionary if it doesn't exist
            if app_name not in cls._models:
                cls._models[app_name] = {}
                logging.info(f"[model_conf] App '{app_name}' initialized in registry")
            
            app_models = cls._models.get(app_name)
            registered_count = 0
            for model in models_list:
                model_name = model.__name__
                # بررسی اینکه آیا قبلاً register شده یا نه
                if model_name in app_models:
                    logging.warning(f"[model_conf] Model '{model_name}' already registered in app '{app_name}', overwriting...")
                app_models[model_name] = model
                registered_count += 1
                logging.info(f"[model_conf] Model '{model_name}' registered in app '{app_name}'")
            
            logging.info(f"[model_conf] Total {registered_count} model(s) registered for app '{app_name}'")
        except Exception as e:
            logging.error(f"[model_conf] Error registering models for app '{app_name}': {e}")
            raise e
    
    @classmethod
    def get_app_models(
        cls, 
        app_name: str, 
        model_names: Optional[List[str]] = None
    ) -> Dict[str, Type[models.Model]]:
        """
        Get models for an app as a dictionary (name -> model class).
        
        Args:
            app_name: Name of the Django app
            model_names: Optional list of model names to retrieve. 
                        If None, returns all models for the app.
        
        Returns:
            Dictionary mapping model names to model classes
        """
        if app_name not in cls._models:
            logging.warning(f"App '{app_name}' not found in registry")
            return {}
        
        if model_names:
            # Get specific models by name
            imported_models: Dict[str, Type[models.Model]] = {}
            app_models = cls._models.get(app_name, {})
            for model_name in model_names:
                try:
                    model = app_models.get(model_name)
                    if model:
                        imported_models[model_name] = model
                    else:
                        logging.warning(f"Model '{model_name}' not found in app '{app_name}'")
                except Exception as e:
                    logging.error(f"Error getting model '{model_name}': {e}")
            return imported_models
        else:
            # Get all models for the app - return a copy to prevent external modifications
            app_models = cls._models.get(app_name, {})
            return dict(app_models)

    @classmethod
    def get_model(cls, app_name: str, model_name: str) -> Type[models.Model]:
        """
        Get a specific model by app name and model name.
        
        Args:
            app_name: Name of the Django app
            model_name: Name of the model class
        
        Returns:
            Model class
        
        Raises:
            KeyError: If app_name or model_name not found in registry
        
        Example:
            ```python
            from core_shared.dependencies import Config
            
            # Get RFQ model
            RFQ = Config.get_model("rfq", "RFQ")
            
            # Use the model
            rfqs = RFQ.objects.all()
            ```
        """
        try:
            app_models = cls._models.get(app_name)
            if app_models is None:
                raise KeyError(f"App '{app_name}' not found in registry")
            model = app_models.get(model_name)
            if model is None:
                raise KeyError(f"Model '{model_name}' not found in app '{app_name}'")
            return model
        except KeyError as e:
            logging.error(str(e))
            raise