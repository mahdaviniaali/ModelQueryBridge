# Comparison with Django ORM

This document compares `core_shared` with direct Django ORM usage to help you understand when to use each approach.

## Overview

| Aspect | core_shared | Django ORM |
|--------|-------------|------------|
| **Purpose** | Learning/Educational | Production Use |
| **Complexity** | Higher | Lower |
| **Abstraction** | High | Low |
| **Flexibility** | Limited | Unlimited |
| **CRUD Support** | Partial (Read only) | Complete |
| **Query Features** | Basic | Advanced |
| **Production Ready** | No | Yes |

## Side-by-Side Comparison

### Basic Query

#### Django ORM

```python
# Simple query
rfqs = RFQ.objects.all()

# With field selection
rfqs = RFQ.objects.only("id", "title", "status")

# With related models
rfqs = RFQ.objects.select_related("user", "category").prefetch_related("items")
```

#### core_shared

```python
from core_shared.infrastructure.adapters.rfq_adapter_adapter import SpecificModelAdapter

# Create adapter
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ",
    options={
        "fields": ["id", "title", "status"],
        "related": {
            "user": {"fields": ["id", "full_name"]},
            "category": {"fields": ["id", "title"]},
            "items": {"fields": ["id", "material_type"]}
        }
    }
)

# Get data
rfqs = adapter.get_data()
```

**Verdict**: Django ORM is simpler for basic queries. `core_shared` requires more setup but provides declarative options.

### Filtering

#### Django ORM

```python
# Simple filter
rfqs = RFQ.objects.filter(status="published")

# Multiple filters
rfqs = RFQ.objects.filter(status="published", is_active=True)

# Lookup expressions
rfqs = RFQ.objects.filter(user__id=5, category__slug="electronics")
```

#### core_shared

```python
# Same filtering, but through adapter
rfqs = adapter.get_data(filters={"status": "published"})
rfqs = adapter.get_data(filters={"status": "published", "is_active": True})
rfqs = adapter.get_data(filters={"user__id": 5, "category__slug": "electronics"})
```

**Verdict**: Similar functionality. `core_shared` adds validation but requires adapter setup.

### Query Optimization

#### Django ORM

```python
# Manual optimization
rfqs = RFQ.objects.select_related("user", "category").prefetch_related(
    "items", "items__packaging_type"
).only("id", "title", "status")

# Easy to forget or make mistakes
rfqs = RFQ.objects.all()  # Oops! N+1 queries!
```

#### core_shared

```python
# Declarative optimization
adapter = SpecificModelAdapter(
    app_name="rfq",
    model_name="RFQ",
    options={
        "fields": ["id", "title", "status"],
        "related": {
            "user": {"fields": ["id", "full_name"]},
            "category": {"fields": ["id", "title"]},
            "items": {
                "fields": ["id", "material_type"],
                "related": {
                    "packaging_type": {"fields": ["id", "title"]}
                }
            }
        }
    }
)

# Always optimized
rfqs = adapter.get_data()
```

**Verdict**: `core_shared` enforces optimization through declarative options. Django ORM requires manual optimization.

### Complex Queries

#### Django ORM

```python
# Annotate
from django.db.models import Count, Avg

rfqs = RFQ.objects.annotate(
    item_count=Count("items"),
    avg_quantity=Avg("items__quantity")
).filter(item_count__gt=5)

# Aggregate
from django.db.models import Sum

total = RFQ.objects.aggregate(total_items=Sum("items__quantity"))

# Complex filtering
from django.db.models import Q

rfqs = RFQ.objects.filter(
    Q(status="published") | Q(status="draft"),
    user__is_active=True
).exclude(deleted_at__isnull=False)
```

#### core_shared

```python
# ❌ NOT SUPPORTED
# core_shared does not support annotate(), aggregate(), or complex Q objects
```

**Verdict**: Django ORM wins. `core_shared` doesn't support advanced query features.

### CRUD Operations

#### Django ORM

```python
# Create
rfq = RFQ.objects.create(
    title="New RFQ",
    status="draft",
    user=user
)

# Update
rfq.status = "published"
rfq.save()

# Bulk update
RFQ.objects.filter(status="draft").update(status="archived")

# Delete
rfq.delete()

# Bulk delete
RFQ.objects.filter(status="archived").delete()
```

#### core_shared

```python
# ❌ NOT IMPLEMENTED
# create_model(), update_model(), delete_model() are stubs

# Must use Django ORM directly
rfq = RFQ.objects.create(...)  # Direct ORM usage
```

**Verdict**: Django ORM is required for CRUD. `core_shared` only supports Read operations.

### Transaction Management

#### Django ORM

```python
from django.db import transaction

@transaction.atomic
def create_rfq_with_items(user, rfq_data, items_data):
    rfq = RFQ.objects.create(user=user, **rfq_data)
    for item_data in items_data:
        RFQItem.objects.create(rfq=rfq, **item_data)
    return rfq
```

#### core_shared

```python
# ❌ NO TRANSACTION SUPPORT
# Must manage transactions externally

from django.db import transaction

@transaction.atomic
def create_rfq_with_items(user, rfq_data, items_data):
    # Still need to use Django ORM directly
    rfq = RFQ.objects.create(user=user, **rfq_data)
    for item_data in items_data:
        RFQItem.objects.create(rfq=rfq, **item_data)
    return rfq
```

**Verdict**: Django ORM has built-in transaction support. `core_shared` requires external management.

## Advantages

### core_shared Advantages

1. **Declarative Optimization**
   - Options are declared upfront
   - Harder to forget optimizations
   - Self-documenting

2. **Validation**
   - Validates filter fields
   - Validates model registration
   - Catches errors early

3. **Consistency**
   - Same pattern for all queries
   - Enforces best practices
   - Reduces mistakes

4. **Learning Value**
   - Great for understanding patterns
   - Educational resource
   - Architecture demonstration

### Django ORM Advantages

1. **Complete Feature Set**
   - Full CRUD support
   - Advanced queries (annotate, aggregate)
   - Complex filtering (Q objects)
   - Transaction management

2. **Simplicity**
   - Direct and straightforward
   - No abstraction overhead
   - Easy to understand

3. **Flexibility**
   - Can do anything
   - No limitations
   - Full control

4. **Production Ready**
   - Battle-tested
   - Well-documented
   - Community support

5. **Performance**
   - No abstraction overhead
   - Direct database access
   - Optimized by Django team

## Disadvantages

### core_shared Disadvantages

1. **Limited Features**
   - Only Read operations
   - No annotate/aggregate
   - No complex queries

2. **Complexity**
   - More setup required
   - Additional abstraction layer
   - Steeper learning curve

3. **Overhead**
   - Additional code to maintain
   - Performance overhead (minimal)
   - More dependencies

4. **Not Production Ready**
   - Missing features
   - Limited use cases
   - Incomplete implementation

### Django ORM Disadvantages

1. **Easy to Make Mistakes**
   - Can forget optimizations
   - N+1 queries common
   - No enforcement

2. **Manual Optimization**
   - Must remember select_related
   - Must remember prefetch_related
   - Easy to miss optimizations

3. **No Validation**
   - Invalid fields cause runtime errors
   - No early validation
   - Harder to debug

## Use Cases

### When to Use core_shared

1. **Learning**
   - Understanding Hexagonal Architecture
   - Learning query optimization
   - Educational purposes

2. **Simple Read Operations**
   - Basic queries with related models
   - Field selection needed
   - N+1 prevention important

3. **Reference Implementation**
   - Architecture patterns
   - Design examples
   - Code samples

### When to Use Django ORM

1. **Production Applications**
   - Real-world projects
   - Full CRUD needed
   - Complex queries required

2. **Advanced Features**
   - Annotate/aggregate needed
   - Complex filtering
   - Custom SQL

3. **Performance Critical**
   - Maximum performance needed
   - No abstraction overhead
   - Direct control required

4. **Full Control**
   - Need all Django features
   - Custom queries
   - Database-specific features

## Performance Comparison

### Query Execution

Both approaches generate similar SQL queries when optimized:

**Django ORM**:
```python
rfqs = RFQ.objects.select_related("user").prefetch_related("items").only("id", "title")
```

**core_shared**:
```python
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
```

**Result**: Similar SQL queries. `core_shared` has minimal overhead from abstraction.

### Memory Usage

Both are similar when using field selection. `core_shared` enforces it, Django ORM requires manual `only()`.

### Development Time

- **Django ORM**: Faster for simple queries
- **core_shared**: More setup time, but consistent patterns

## Code Examples

### Example 1: Simple List View

#### Django ORM

```python
def get_rfqs(request):
    rfqs = RFQ.objects.select_related("user", "category").prefetch_related("items")
    return [{"id": r.id, "title": r.title, "user": r.user.full_name} for r in rfqs]
```

#### core_shared

```python
def get_rfqs(request):
    adapter = SpecificModelAdapter(
        app_name="rfq",
        model_name="RFQ",
        options={
            "fields": ["id", "title"],
            "related": {
                "user": {"fields": ["id", "full_name"]},
                "category": {"fields": ["id", "title"]},
                "items": {"fields": ["id", "material_type"]}
            }
        }
    )
    rfqs = adapter.get_data()
    return [{"id": r.id, "title": r.title, "user": r.user.full_name} for r in rfqs]
```

**Verdict**: Django ORM is simpler for this use case.

### Example 2: Complex Query with Aggregation

#### Django ORM

```python
from django.db.models import Count, Avg

def get_rfq_stats():
    return RFQ.objects.annotate(
        item_count=Count("items"),
        avg_quantity=Avg("items__quantity")
    ).filter(item_count__gt=5)
```

#### core_shared

```python
# ❌ NOT POSSIBLE
# Must use Django ORM directly
def get_rfq_stats():
    return RFQ.objects.annotate(
        item_count=Count("items"),
        avg_quantity=Avg("items__quantity")
    ).filter(item_count__gt=5)
```

**Verdict**: Django ORM is required for complex queries.

### Example 3: Creating Records

#### Django ORM

```python
def create_rfq(user, title, description):
    return RFQ.objects.create(
        user=user,
        title=title,
        description=description,
        status="draft"
    )
```

#### core_shared

```python
# ❌ NOT IMPLEMENTED
# Must use Django ORM directly
def create_rfq(user, title, description):
    return RFQ.objects.create(
        user=user,
        title=title,
        description=description,
        status="draft"
    )
```

**Verdict**: Django ORM is required for CRUD operations.

## Migration Path

### From Django ORM to core_shared

**Not Recommended**: `core_shared` is a learning project, not a replacement for Django ORM.

### From core_shared to Django ORM

**Recommended**: For production applications, use Django ORM directly.

## Conclusion

### Use Django ORM When:

- ✅ Building production applications
- ✅ Need full CRUD operations
- ✅ Require advanced query features
- ✅ Want maximum flexibility
- ✅ Need best performance

### Use core_shared When:

- ✅ Learning architectural patterns
- ✅ Understanding query optimization
- ✅ Educational purposes
- ✅ Simple read operations only
- ✅ Reference implementation needed

### Final Recommendation

**For Production**: Use Django ORM directly. It's battle-tested, well-documented, and provides all features you need.

**For Learning**: Use `core_shared` to understand Hexagonal Architecture and query optimization patterns. Then apply these concepts using Django ORM in production.

**Best Approach**: Learn from `core_shared`, apply concepts with Django ORM in production.

---

See also:
- [ARCHITECTURE.md](ARCHITECTURE.md) - Architecture details
- [EXAMPLES.md](EXAMPLES.md) - Usage examples
- [LEARNING.md](LEARNING.md) - Learning resources


