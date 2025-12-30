# Usage Examples

This document provides comprehensive examples of using `core_shared` library.

## Table of Contents

- [Basic Usage](#basic-usage)
- [Advanced Usage](#advanced-usage)
- [Filter Examples](#filter-examples)
- [Field Selection](#field-selection)
- [Nested Relations](#nested-relations)
- [Performance Optimization](#performance-optimization)
- [Error Handling](#error-handling)
- [Real-World Scenarios](#real-world-scenarios)

## Basic Usage

### Simple Query

```python
from core_shared.infrastructure.adapters.rfq_adapter_adapter import SpecificModelAdapter

# Create adapter without options (uses all fields)
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ"
)

# Get all RFQs
all_rfqs = adapter.get_data()

# Iterate over results
for rfq in all_rfqs:
    print(rfq.title)
```

### With Basic Options

```python
# Create adapter with field selection
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ",
    options={
        "fields": ["id", "title", "status", "description"]
    }
)

# Get all records
rfqs = adapter.get_data()

# Access fields
for rfq in rfqs:
    print(f"{rfq.id}: {rfq.title} - {rfq.status}")
```

### With Excluded Fields

```python
# Exclude sensitive or unnecessary fields
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ",
    options={
        "fields": ["id", "title", "status"],
        "exclude": ["deleted_at", "internal_notes"]
    }
)

rfqs = adapter.get_data()
```

## Advanced Usage

### With Related Models

```python
# Include related models with field selection
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ",
    options={
        "fields": ["id", "title", "status"],
        "related": {
            "user": {
                "fields": ["id", "phone_number", "full_name"],
                "exclude": ["password", "email"]
            },
            "category": {
                "fields": ["id", "title", "slug"]
            }
        }
    }
)

rfqs = adapter.get_data()

# Access related data (no N+1 queries!)
for rfq in rfqs:
    print(f"{rfq.title} by {rfq.user.full_name}")
    print(f"Category: {rfq.category.title}")
```

### With Nested Relations

```python
# Deep nested relationships
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ",
    options={
        "fields": ["id", "title"],
        "related": {
            "items": {
                "fields": ["id", "material_type", "quantity"],
                "related": {
                    "packaging_type": {
                        "fields": ["id", "title"]
                    },
                    "unit": {
                        "fields": ["id", "name"]
                    }
                }
            },
            "user": {
                "fields": ["id", "full_name"],
                "related": {
                    "company": {
                        "fields": ["id", "name"]
                    }
                }
            }
        }
    }
)

rfqs = adapter.get_data()

# Access deeply nested data efficiently
for rfq in rfqs:
    print(f"RFQ: {rfq.title}")
    for item in rfq.items.all():
        print(f"  - {item.material_type} ({item.quantity} {item.unit.name})")
        print(f"    Packaging: {item.packaging_type.title}")
```

## Filter Examples

### Simple Filters

```python
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ",
    options={"fields": ["id", "title", "status"]}
)

# Filter by single field
published_rfqs = adapter.get_data(filters={"status": "published"})

# Filter by multiple fields
active_published = adapter.get_data(filters={
    "status": "published",
    "is_active": True
})
```

### Lookup Expressions

```python
# Filter by related model field
user_rfqs = adapter.get_data(filters={"user__id": 5})

# Filter by related model's field
company_rfqs = adapter.get_data(filters={"user__company__id": 10})

# Multiple lookup levels
filtered = adapter.get_data(filters={
    "status": "published",
    "user__is_active": True,
    "category__slug": "electronics"
})
```

### Combining Filters and Options

```python
# Optimize query with both options and filters
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ",
    options={
        "fields": ["id", "title", "status"],
        "related": {
            "user": {"fields": ["id", "full_name"]},
            "category": {"fields": ["id", "title"]}
        }
    }
)

# Apply filters to optimized query
results = adapter.get_data(filters={
    "status": "published",
    "user__id": 5
})

# Results are already optimized - no N+1 queries!
for rfq in results:
    print(f"{rfq.title} by {rfq.user.full_name}")
```

## Field Selection

### Selecting Specific Fields

```python
# Only load necessary fields (reduces memory and bandwidth)
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ",
    options={
        "fields": ["id", "title", "status"]  # Only these fields loaded
    }
)

rfqs = adapter.get_data()
# Each rfq only has id, title, status fields loaded
```

### Excluding Fields

```python
# Exclude sensitive or large fields
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ",
    options={
        "exclude": ["deleted_at", "internal_notes", "large_text_field"]
    }
)

rfqs = adapter.get_data()
# All fields except excluded ones are loaded
```

### Field Selection in Related Models

```python
# Select specific fields in related models
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ",
    options={
        "fields": ["id", "title"],
        "related": {
            "user": {
                "fields": ["id", "full_name"],  # Only these fields
                "exclude": ["password", "email"]  # Exclude these
            }
        }
    }
)
```

## Nested Relations

### One-to-Many Relations

```python
# RFQ has many Items
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ",
    options={
        "fields": ["id", "title"],
        "related": {
            "items": {  # Reverse ForeignKey
                "fields": ["id", "material_type", "quantity"],
                "related": {
                    "packaging_type": {  # ForeignKey in Item
                        "fields": ["id", "title"]
                    }
                }
            }
        }
    }
)

rfqs = adapter.get_data()

for rfq in rfqs:
    print(f"RFQ: {rfq.title}")
    for item in rfq.items.all():  # Prefetched efficiently
        print(f"  Item: {item.material_type}")
        print(f"    Packaging: {item.packaging_type.title}")
```

### Many-to-Many Relations

```python
# If RFQ has ManyToMany relation
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ",
    options={
        "fields": ["id", "title"],
        "related": {
            "tags": {  # ManyToMany
                "fields": ["id", "name", "slug"]
            }
        }
    }
)

rfqs = adapter.get_data()

for rfq in rfqs:
    print(f"RFQ: {rfq.title}")
    for tag in rfq.tags.all():  # Prefetched efficiently
        print(f"  Tag: {tag.name}")
```

## Performance Optimization

### Preventing N+1 Queries

```python
# ❌ BAD: Without optimization (N+1 queries)
rfqs = RFQ.objects.all()
for rfq in rfqs:
    print(rfq.user.full_name)  # Query for each RFQ!
    for item in rfq.items.all():  # Query for each RFQ!
        print(item.material_type)

# ✅ GOOD: With core_shared (optimized queries)
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ",
    options={
        "fields": ["id", "title"],
        "related": {
            "user": {"fields": ["id", "full_name"]},
            "items": {"fields": ["id", "material_type"]}
        }
    }
)

rfqs = adapter.get_data()
for rfq in rfqs:
    print(rfq.user.full_name)  # Already loaded!
    for item in rfq.items.all():  # Already prefetched!
        print(item.material_type)
```

### Field Selection for Performance

```python
# Load only necessary fields to reduce memory
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ",
    options={
        "fields": ["id", "title", "status"],  # Skip large fields
        "exclude": ["description", "large_json_field"]
    }
)

# Much faster and uses less memory
rfqs = adapter.get_data()
```

### Combining Optimizations

```python
# Maximum optimization: selective fields + related models + filters
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ",
    options={
        "fields": ["id", "title", "status"],
        "related": {
            "user": {"fields": ["id", "full_name"]},
            "items": {
                "fields": ["id", "material_type"],
                "related": {
                    "packaging_type": {"fields": ["id", "title"]}
                }
            }
        }
    }
)

# Filtered and optimized query
results = adapter.get_data(filters={"status": "published"})
```

## Error Handling

### Invalid Model

```python
from core_shared.infrastructure.exceptions import ModelNotFoundError

try:
    adapter = SpecificModelAdapter(
        app_name="rfq",
        model_name="NonExistentModel"
    )
except ModelNotFoundError as e:
    print(f"Model not found: {e}")
    # Make sure model is registered in Config
```

### Invalid Filter Field

```python
from core_shared.infrastructure.exceptions import InvalidFilterFieldError

adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ"
)

try:
    # Invalid field name
    results = adapter.get_data(filters={"invalid_field": "value"})
except InvalidFilterFieldError as e:
    print(f"Invalid filter field: {e}")
    print(f"Valid fields: {e.valid_fields}")
```

### Invalid Options

```python
from core_shared.infrastructure.exceptions import InvalidOptionsError

try:
    adapter = SpecificModelAdapter(
        app_name="rfq",
        model_name="RFQ",
        options={
            "fields": ["non_existent_field"],  # Invalid field
            "related": {
                "invalid_relation": {}  # Invalid relation
            }
        }
    )
except InvalidOptionsError as e:
    print(f"Invalid options: {e}")
```

## Real-World Scenarios

### Scenario 1: API Endpoint

```python
# In a Django REST Framework view
from rest_framework.views import APIView
from rest_framework.response import Response
from core_shared.infrastructure.adapters.rfq_adapter_adapter import SpecificModelAdapter

class RFQListView(APIView):
    def get(self, request):
        # Create optimized adapter
        adapter = SpecificModelAdapter(
            app_name="rfq",
            model_name="RFQ",
            options={
                "fields": ["id", "title", "status", "created_at"],
                "related": {
                    "user": {"fields": ["id", "full_name"]},
                    "category": {"fields": ["id", "title"]}
                }
            }
        )
        
        # Apply filters from query params
        filters = {}
        if request.query_params.get("status"):
            filters["status"] = request.query_params.get("status")
        if request.query_params.get("user_id"):
            filters["user__id"] = request.query_params.get("user_id")
        
        # Get optimized results
        rfqs = adapter.get_data(filters=filters)
        
        # Serialize (no N+1 queries!)
        data = [{
            "id": rfq.id,
            "title": rfq.title,
            "status": rfq.status,
            "user": rfq.user.full_name,
            "category": rfq.category.title
        } for rfq in rfqs]
        
        return Response(data)
```

### Scenario 2: Bulk Export

```python
# Export RFQs with all related data efficiently
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ",
    options={
        "fields": ["id", "title", "status", "description"],
        "related": {
            "user": {
                "fields": ["id", "full_name", "phone_number"],
                "related": {
                    "company": {"fields": ["id", "name"]}
                }
            },
            "items": {
                "fields": ["id", "material_type", "quantity"],
                "related": {
                    "packaging_type": {"fields": ["id", "title"]}
                }
            }
        }
    }
)

# Get all RFQs (optimized)
rfqs = adapter.get_data()

# Export to CSV (no N+1 queries!)
import csv
with open("rfqs_export.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["ID", "Title", "User", "Company", "Items"])
    
    for rfq in rfqs:
        items_str = ", ".join([
            f"{item.material_type} ({item.quantity})"
            for item in rfq.items.all()
        ])
        writer.writerow([
            rfq.id,
            rfq.title,
            rfq.user.full_name,
            rfq.user.company.name,
            items_str
        ])
```

### Scenario 3: Dashboard Statistics

```python
# Get data for dashboard (optimized)
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ",
    options={
        "fields": ["id", "title", "status", "created_at"],
        "related": {
            "user": {"fields": ["id", "full_name"]},
            "category": {"fields": ["id", "title"]}
        }
    }
)

# Get published RFQs
published_rfqs = adapter.get_data(filters={"status": "published"})

# Calculate statistics (no additional queries!)
stats = {
    "total": published_rfqs.count(),
    "by_category": {},
    "by_user": {}
}

for rfq in published_rfqs:
    # All data already loaded
    category = rfq.category.title
    user = rfq.user.full_name
    
    stats["by_category"][category] = stats["by_category"].get(category, 0) + 1
    stats["by_user"][user] = stats["by_user"].get(user, 0) + 1

print(stats)
```

## Best Practices

1. **Always specify fields**: Don't load unnecessary data
2. **Use related options**: Prevent N+1 queries
3. **Validate filters**: Handle InvalidFilterFieldError
4. **Register models**: Ensure models are registered in Config
5. **Combine optimizations**: Use fields + related + filters together
6. **Handle errors**: Always wrap in try-except for production code

## Common Pitfalls

1. **Forgetting to register models**: Models must be registered in Config
2. **Invalid field names**: Check field names before using
3. **Invalid relations**: Ensure relation names match model fields
4. **Not using options**: Always specify options for optimization
5. **N+1 queries**: Always use related options for related models

## Next Steps

- See [ARCHITECTURE.md](ARCHITECTURE.md) for architecture details
- See [COMPARISON.md](COMPARISON.md) for comparison with Django ORM
- See [LEARNING.md](LEARNING.md) for learning resources


