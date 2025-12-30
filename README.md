# Core Shared - Django Query Optimization Library

> **Learning Project** | **Alpha** | **Educational Resource**

A lightweight library for optimized Django queries following **Hexagonal Architecture** principles. This project was created as a learning exercise to understand architectural patterns, query optimization, and abstraction layers in Django.

## Project Status

**⚠️ This is a learning project** - Created to understand Hexagonal Architecture and Django query optimization patterns. It's **not production-ready** but serves as a good educational resource for:

- Understanding Hexagonal Architecture (Ports & Adapters)
- Learning Django query optimization techniques
- Practicing Repository Pattern implementation
- Exploring abstraction layers in Django

**Current Version**: `0.1.0` (Alpha)

## Learning Objectives

By exploring this library, you'll learn:

- **Hexagonal Architecture**: How to structure applications using Ports & Adapters pattern
- **Query Optimization**: Techniques for optimizing Django queries (select_related, prefetch_related)
- **Repository Pattern**: Abstracting data access logic from business logic
- **Dependency Injection**: Managing dependencies through interfaces
- **Design Patterns**: Practical implementation of common design patterns

## Features

### ✅ Implemented

- **Automatic Query Optimization**
  - `select_related` for ForeignKey/OneToOne relationships
  - `prefetch_related` for ManyToMany and reverse relationships
  - Field selection and exclusion (`only()`, `defer()`)
  - No N+1 query problems

- **SpecificModelAdapter**
  - Works with a specific Django model
  - Configurable options for query optimization
  - Filter validation
  - Nested relations support

- **OptionsManager**
  - Declarative query options
  - Field selection/exclusion
  - Nested relationship configuration

- **Config Registry**
  - Centralized model registration
  - Type-safe model retrieval

### ⚠️ Limitations

**Important**: This library has significant limitations:

1. **CRUD Operations Incomplete**
   - Only `Read` operations are fully implemented
   - `Create`, `Update`, `Delete` are stubs (not implemented)

2. **Single Model Per Instance**
   - Each adapter works with only one model
   - Cannot handle multi-model operations in a single adapter

3. **Manual Model Registration**
   - Models must be manually registered in `Config`
   - No auto-discovery mechanism

4. **Limited Query Features**
   - No support for `annotate()`, `aggregate()`, or complex queries
   - Basic filtering only

5. **No Transaction Management**
   - Transactions must be managed externally

## Use Cases

### ✅ When to Use (Learning/Educational)

- **Learning Hexagonal Architecture**: Understanding Ports & Adapters pattern
- **Understanding Query Optimization**: Seeing how Django queries can be optimized
- **Reference Implementation**: Using as a reference for architectural patterns
- **Educational Projects**: Teaching/learning about Django architecture

### ❌ When NOT to Use

- **Production Applications**: Not recommended for production use
- **Complex Queries**: If you need `annotate()`, `aggregate()`, or complex queries
- **Multi-Model Operations**: If you need to work with multiple models simultaneously
- **Full CRUD**: If you need complete CRUD operations

## Quick Start

### Installation

Install in editable mode:

```bash
pip install -e .
```

### Basic Usage

```python
from core_shared.infrastructure.adapters.rfq_adapter_adapter import SpecificModelAdapter

# Create adapter with options
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ",
    options={
        "fields": ["id", "title", "status", "description"],
        "exclude": ["deleted_at"],
        "related": {
            "user": {
                "fields": ["id", "phone_number", "full_name"],
                "exclude": ["password"]
            },
            "items": {
                "fields": ["id", "material_type", "quantity"],
                "related": {
                    "packaging_type": {
                        "fields": ["id", "title"]
                    }
                }
            }
        }
    }
)

# Get all records
all_rfqs = adapter.get_data()

# Get filtered records
published_rfqs = adapter.get_data(filters={"status": "published", "is_active": True})

# Get specific record
rfq = adapter.get_data(filters={"id": 1}).first()
```

### Model Registration

Before using the adapter, register your models:

```python
# In your app's apps.py
from django.apps import AppConfig
from core_shared.dependencies import Config

class MyAppConfig(AppConfig):
    name = 'my_app'
    
    def ready(self):
        from .models import MyModel, AnotherModel
        Config.register(self.name, [MyModel, AnotherModel])
```

## Documentation

- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Detailed architecture documentation and design decisions
- **[EXAMPLES.md](EXAMPLES.md)** - Comprehensive usage examples
- **[COMPARISON.md](COMPARISON.md)** - Comparison with Django ORM
- **[LEARNING.md](LEARNING.md)** - Learning guide and resources
- **[CHANGELOG.md](CHANGELOG.md)** - Version history and future plans

## Structure

```
core_shared/
├── dependencies/          # Dependency injection and configuration
│   └── model_conf.py      # Model registry (Config class)
│
├── infrastructure/         # Infrastructure layer implementations
│   ├── adapters/          # Model adapters
│   │   ├── options.py     # OptionsManager for query optimization
│   │   └── rfq_adapter_adapter.py  # SpecificModelAdapter
│   ├── query_set/         # Custom QuerySet implementations
│   │   └── set_query_set.py  # OptionsQuerySet and Manager
│   └── repositories/      # Repository implementations
│       └── model_adapter_repo.py  # ModelAdapterRepo (abstract base)
│
├── shared_ports/          # Port (Interface) definitions
│   └── model_adapter_port.py  # ModelAdapterPort interface
│
└── tests/                # Test files and fixtures
    ├── fixtures/         # Test data generators
    └── test_adapter.py   # Adapter tests
```

## Query Optimization

The library automatically optimizes queries:

- **ForeignKey/OneToOne**: Uses `select_related` (JOIN in SQL)
- **ManyToMany/Reverse**: Uses `prefetch_related` (separate optimized queries)
- **Field Selection**: Uses `only()` and `defer()` when appropriate
- **No N+1 Problems**: All related data is prefetched efficiently

## Architecture

This library follows **Hexagonal Architecture** (Ports & Adapters):

- **Ports** (`shared_ports/`): Interfaces that define contracts
- **Adapters** (`infrastructure/adapters/`): Implementations of ports
- **Repositories** (`infrastructure/repositories/`): Data access abstractions

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed architecture documentation.

## Testing

Run tests:

```bash
python manage.py test core_shared.tests
```

Or run specific test file:

```bash
python manage.py shell -c "exec(open('core_shared/tests/test_adapter.py', encoding='utf-8').read())"
```

## Type Hints

All classes and methods include complete type hints for better IDE support and type safety.

## Logging

The library uses Python's `logging` module for debugging and monitoring. Set logging level to `DEBUG` to see query optimization details.

## Contributing / Learning

This is a learning project. If you want to:

- **Learn**: See [LEARNING.md](LEARNING.md) for learning resources
- **Understand**: See [ARCHITECTURE.md](ARCHITECTURE.md) for architecture details
- **Compare**: See [COMPARISON.md](COMPARISON.md) for comparison with Django ORM
- **Examples**: See [EXAMPLES.md](EXAMPLES.md) for usage examples

## License

MIT License

## Author

ali_mahdavinia (alimahdavinia125@gmail.com)

---

**Remember**: This is a learning project. Use it to understand architectural patterns, not for production applications.
