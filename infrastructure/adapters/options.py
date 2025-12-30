"""
OptionsManager for managing query optimization options

This module provides OptionsManager class for declaratively configuring query
optimization options including field selection, exclusion, and nested relationships.

See EXAMPLES.md for comprehensive usage examples.
"""
from typing import List, Dict, Optional, Any, Union


class OptionsManager:
    """
    Manager class for query optimization options.
    
    This class manages options for model queries in a declarative way, allowing
    you to specify what fields to include/exclude and which related models to
    prefetch. This helps prevent N+1 queries and reduces memory usage.
    
    **Purpose**:
        - Declarative query configuration
        - Field selection/exclusion
        - Nested relationship configuration
        - Query optimization enforcement
    
    **Features**:
        - Field selection: Specify which fields to load
        - Field exclusion: Specify which fields to skip
        - Nested relations: Configure related models recursively
        - Dictionary-based initialization: Easy configuration from dict
    
    **Example - Direct Initialization**:
        ```python
        options = OptionsManager(
            fields=["id", "title", "status"],
            exclude=["deleted_at", "password"],
            related={
                "user": OptionsManager(
                    fields=["id", "phone_number", "full_name"],
                    exclude=["password"]
                ),
                "items": OptionsManager(
                    fields=["id", "material_type", "quantity"],
                    related={
                        "packaging_type": OptionsManager(
                            fields=["id", "title"]
                        )
                    }
                )
            }
        )
        ```
    
    **Example - Dictionary Initialization**:
        ```python
        # More convenient for configuration
        options = OptionsManager.from_dict({
            "fields": ["id", "title", "status"],
            "exclude": ["deleted_at"],
            "related": {
                "user": {
                    "fields": ["id", "full_name"],
                    "exclude": ["password", "email"]
                },
                "items": {
                    "fields": ["id", "material_type"],
                    "related": {
                        "packaging_type": {
                            "fields": ["id", "title"]
                        }
                    }
                }
            }
        })
        ```
    
    **Usage in Adapter**:
        ```python
        adapter = SpecificModelAdapter(
            app_name="rfq",
            model_name="RFQ",
            options=options  # OptionsManager instance or dict
        )
        ```
    
    **See Also**:
        - EXAMPLES.md: Comprehensive examples
        - ARCHITECTURE.md: Architecture documentation
        - COMPARISON.md: Comparison with Django ORM
    """
    
    def __init__(
        self,
        fields: Optional[List[str]] = None,
        exclude: Optional[List[str]] = None,
        related: Optional[Dict[str, 'OptionsManager']] = None
    ) -> None:
        """
        Initialize OptionsManager.
        
        Args:
            fields: Optional list of field names to include in query.
                   If specified, only these fields will be loaded (using `only()`).
                   If empty/None, all fields are loaded (unless exclude is specified).
                   Example: ["id", "title", "status"]
        
            exclude: Optional list of field names to exclude from query.
                    These fields will be deferred (using `defer()`).
                    Example: ["deleted_at", "password", "large_text_field"]
        
            related: Optional dictionary mapping relation names to OptionsManager instances.
                    Used to configure nested relationships and their field selection.
                    Keys should match model relation names (ForeignKey, ManyToMany, reverse).
                    Example:
                        {
                            "user": OptionsManager(fields=["id", "full_name"]),
                            "items": OptionsManager(
                                fields=["id", "material_type"],
                                related={
                                    "packaging_type": OptionsManager(fields=["id", "title"])
                                }
                            )
                        }
        
        Note:
            - If both `fields` and `exclude` are specified, `fields` takes precedence
            - `related` can be nested arbitrarily deep
            - Empty lists are treated as "no selection" (all fields)
        
        Example:
            ```python
            # Select specific fields
            options = OptionsManager(fields=["id", "title"])
            
            # Exclude specific fields
            options = OptionsManager(exclude=["password", "deleted_at"])
            
            # Configure related models
            options = OptionsManager(
                fields=["id", "title"],
                related={
                    "user": OptionsManager(fields=["id", "full_name"])
                }
            )
            ```
        """
        self.fields: List[str] = fields or []
        self.exclude: List[str] = exclude or []
        self.related: Dict[str, 'OptionsManager'] = related or {}

    @classmethod
    def from_dict(cls, option: Dict[str, Any]) -> 'OptionsManager':
        """
        Create OptionsManager from dictionary.
        
        This is a convenience method for creating OptionsManager from a dictionary,
        which is more convenient than direct initialization, especially for nested
        relationships.
        
        Args:
            option: Dictionary with optional keys:
                   - "fields": List of field names to include
                   - "exclude": List of field names to exclude
                   - "related": Dictionary mapping relation names to nested option dicts
                   All keys are optional. Empty dict creates OptionsManager with defaults.
        
        Returns:
            OptionsManager instance with configuration from dictionary.
        
        Raises:
            ValueError: If dictionary structure is invalid.
            TypeError: If values are not of expected types.
        
        Example - Simple:
            ```python
            options = OptionsManager.from_dict({
                "fields": ["id", "title", "status"],
                "exclude": ["deleted_at"]
            })
            ```
        
        Example - With Nested Relations:
            ```python
            options = OptionsManager.from_dict({
                "fields": ["id", "title"],
                "related": {
                    "user": {
                        "fields": ["id", "full_name"],
                        "exclude": ["password"]
                    },
                    "items": {
                        "fields": ["id", "material_type"],
                        "related": {
                            "packaging_type": {
                                "fields": ["id", "title"]
                            }
                        }
                    }
                }
            })
            ```
        
        Example - Empty (Defaults):
            ```python
            # Creates OptionsManager with no fields/exclude and empty related
            options = OptionsManager.from_dict({})
            ```
        
        Note:
            - Nested dictionaries in "related" are automatically converted to OptionsManager
            - If a value in "related" is already an OptionsManager, it's used as-is
            - This method recursively processes nested dictionaries
        """
        related_nodes: Dict[str, OptionsManager] = {}
        if "related" in option:
            for name, conf in option.get("related", {}).items():
                if isinstance(conf, dict):
                    related_nodes[name] = cls.from_dict(conf)
                elif isinstance(conf, OptionsManager):
                    related_nodes[name] = conf

        return cls(
            fields=option.get("fields", []),
            exclude=option.get("exclude", []),
            related=related_nodes
        )
