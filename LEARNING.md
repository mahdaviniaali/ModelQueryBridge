# Learning Guide

This guide helps you learn from `core_shared` library. Whether you're new to Hexagonal Architecture or want to understand query optimization, this guide will help you get the most out of this learning project.

## Learning Objectives

By studying `core_shared`, you will learn:

1. **Hexagonal Architecture (Ports & Adapters)**
   - Understanding the pattern
   - Implementing ports and adapters
   - Separating concerns

2. **Django Query Optimization**
   - Preventing N+1 queries
   - Using select_related and prefetch_related
   - Field selection strategies

3. **Repository Pattern**
   - Abstracting data access
   - Creating reusable components
   - Managing dependencies

4. **Design Patterns**
   - Dependency Injection
   - Interface Segregation
   - Single Responsibility

5. **Python Best Practices**
   - Type hints
   - Abstract base classes
   - Error handling

## Prerequisites

Before diving into `core_shared`, you should have:

### Required Knowledge

- **Python**: Intermediate level
  - Classes and inheritance
  - Abstract base classes (ABC)
  - Type hints
  - Decorators

- **Django**: Basic to intermediate
  - Models and ORM
  - QuerySets
  - Relationships (ForeignKey, ManyToMany)
  - select_related and prefetch_related

### Recommended Knowledge

- **Design Patterns**: Basic understanding
  - Repository Pattern
  - Dependency Injection
  - Interface Segregation

- **Architecture**: Basic concepts
  - Layered Architecture
  - Separation of Concerns
  - SOLID principles

## Learning Path

### Step 1: Understand the Problem

**Goal**: Understand why `core_shared` exists

**Activities**:
1. Read [README.md](README.md) - Project Status and Limitations
2. Read [COMPARISON.md](COMPARISON.md) - Why not just use Django ORM?
3. Understand N+1 query problem

**Resources**:
- [Django Query Optimization](https://docs.djangoproject.com/en/stable/topics/db/optimization/)
- [N+1 Query Problem](https://stackoverflow.com/questions/97197/what-is-the-n1-selects-problem-in-orm-object-relational-mapping)

**Time**: 1-2 hours

### Step 2: Explore the Architecture

**Goal**: Understand Hexagonal Architecture

**Activities**:
1. Read [ARCHITECTURE.md](ARCHITECTURE.md) - Complete architecture documentation
2. Study the architecture diagrams
3. Understand each layer (Ports, Adapters, Repositories, Infrastructure)

**Key Concepts**:
- What is Hexagonal Architecture?
- What are Ports?
- What are Adapters?
- How do they work together?

**Resources**:
- [Hexagonal Architecture by Alistair Cockburn](https://alistair.cockburn.us/hexagonal-architecture/)
- [Ports & Adapters Pattern](https://www.thinktocode.com/2018/07/19/ports-and-adapters-architecture/)

**Time**: 2-3 hours

### Step 3: Study the Code

**Goal**: Understand implementation details

**Activities**:
1. Read `shared_ports/model_adapter_port.py` - Interface definition
2. Read `infrastructure/adapters/rfq_adapter_adapter.py` - Implementation
3. Read `infrastructure/adapters/options.py` - Options management
4. Read `dependencies/model_conf.py` - Model registry

**Key Questions**:
- How are interfaces defined?
- How are adapters implemented?
- How do options work?
- How is the model registry used?

**Time**: 3-4 hours

### Step 4: Try Examples

**Goal**: Hands-on experience

**Activities**:
1. Read [EXAMPLES.md](EXAMPLES.md) - All examples
2. Run examples in your Django project
3. Modify examples to understand behavior
4. Create your own examples

**Exercises**:
- Create an adapter for your own model
- Try different options configurations
- Test filter validation
- Measure query performance

**Time**: 2-3 hours

### Step 5: Compare with Django ORM

**Goal**: Understand trade-offs

**Activities**:
1. Read [COMPARISON.md](COMPARISON.md) - Detailed comparison
2. Implement same queries with both approaches
3. Compare code complexity
4. Measure performance differences

**Key Insights**:
- When is abstraction worth it?
- When is direct ORM better?
- What are the trade-offs?

**Time**: 2-3 hours

### Step 6: Apply Concepts

**Goal**: Apply what you learned

**Activities**:
1. Design your own adapter
2. Implement a simple repository pattern
3. Create a port interface
4. Apply patterns to your own project

**Time**: 4-6 hours

## Key Concepts

### 1. Hexagonal Architecture

**What it is**: An architectural pattern that separates application core from external concerns.

**Key Principles**:
- Application core is independent
- External systems are adapters
- Communication through ports (interfaces)

**In core_shared**:
- `ModelAdapterPort` is the port (interface)
- `SpecificModelAdapter` is the adapter (implementation)
- Django ORM is the external system

**Learn More**:
- [Hexagonal Architecture Explained](https://www.youtube.com/watch?v=th4AgBcrEHA)
- [Ports & Adapters in Python](https://www.cosmicpython.com/book/chapter_02_repository.html)

### 2. Ports & Adapters

**Ports**: Interfaces that define contracts
- `ModelAdapterPort` defines what adapters must implement
- Application depends on ports, not implementations

**Adapters**: Implementations of ports
- `SpecificModelAdapter` implements `ModelAdapterPort`
- Can have multiple adapters for same port

**Benefits**:
- Testability (mock adapters)
- Flexibility (swap implementations)
- Decoupling (core independent of external systems)

### 3. Repository Pattern

**What it is**: Abstraction layer for data access

**In core_shared**:
- `ModelAdapterRepo` is abstract base class
- `SpecificModelAdapter` extends it
- Provides common functionality

**Benefits**:
- Centralized data access logic
- Easy to test
- Can swap data sources

### 4. Query Optimization

**N+1 Problem**: Making N+1 queries instead of 1

**Example**:
```python
# BAD: N+1 queries
rfqs = RFQ.objects.all()
for rfq in rfqs:
    print(rfq.user.full_name)  # Query for each RFQ!

# GOOD: 1 query
rfqs = RFQ.objects.select_related("user").all()
for rfq in rfqs:
    print(rfq.user.full_name)  # Already loaded!
```

**In core_shared**:
- Options enforce optimization
- Declarative approach
- Harder to forget

### 5. Dependency Injection

**What it is**: Providing dependencies from outside

**In core_shared**:
- Adapters receive dependencies (model, options)
- Can swap implementations
- Easy to test

**Benefits**:
- Loose coupling
- Testability
- Flexibility

## Exercises

### Exercise 1: Create Your Own Adapter

**Goal**: Understand adapter creation

**Task**: Create an adapter for a model in your project

**Steps**:
1. Register your model in Config
2. Create adapter with options
3. Test basic queries
4. Add related models
5. Test filters

**Expected Outcome**: Working adapter for your model

### Exercise 2: Implement a Port

**Goal**: Understand port definition

**Task**: Create a new port interface

**Steps**:
1. Define abstract methods
2. Document expected behavior
3. Create adapter implementation
4. Test the implementation

**Expected Outcome**: New port and adapter

### Exercise 3: Optimize a Query

**Goal**: Understand query optimization

**Task**: Optimize an existing query

**Steps**:
1. Find a query with N+1 problem
2. Create adapter with proper options
3. Measure query count before/after
4. Compare performance

**Expected Outcome**: Optimized query with fewer database hits

### Exercise 4: Compare Approaches

**Goal**: Understand trade-offs

**Task**: Implement same functionality with both approaches

**Steps**:
1. Implement with Django ORM
2. Implement with core_shared
3. Compare code complexity
4. Compare performance
5. Document trade-offs

**Expected Outcome**: Understanding of when to use each approach

## Resources

### Books

1. **"Architecture Patterns with Python"** by Harry Percival
   - Chapter on Repository Pattern
   - Hexagonal Architecture examples

2. **"Clean Architecture"** by Robert C. Martin
   - SOLID principles
   - Dependency rules
   - Architecture patterns

### Articles

1. [Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/)
2. [Django Query Optimization](https://docs.djangoproject.com/en/stable/topics/db/optimization/)
3. [Repository Pattern in Python](https://www.cosmicpython.com/book/chapter_02_repository.html)

### Videos

1. [Hexagonal Architecture Explained](https://www.youtube.com/watch?v=th4AgBcrEHA)
2. [Django Query Optimization](https://www.youtube.com/watch?v=W2Z7fbCLSTw)
3. [Design Patterns in Python](https://www.youtube.com/playlist?list=PLrmLmBdmIlpsHaNTPP_jHHDx_os9ItYXr)

### Documentation

1. [Django ORM Documentation](https://docs.djangoproject.com/en/stable/topics/db/)
2. [Python ABC Documentation](https://docs.python.org/3/library/abc.html)
3. [Type Hints Documentation](https://docs.python.org/3/library/typing.html)

## What You'll Learn

### Technical Skills

- ✅ Hexagonal Architecture implementation
- ✅ Repository Pattern usage
- ✅ Query optimization techniques
- ✅ Dependency Injection
- ✅ Interface design
- ✅ Python type hints
- ✅ Abstract base classes

### Architectural Understanding

- ✅ Separation of concerns
- ✅ Dependency inversion
- ✅ Interface segregation
- ✅ Single responsibility
- ✅ Open/closed principle

### Best Practices

- ✅ Code organization
- ✅ Documentation
- ✅ Error handling
- ✅ Type safety
- ✅ Testing strategies

## Common Questions

### Q: Why use Hexagonal Architecture?

**A**: It provides separation of concerns, testability, and flexibility. The application core is independent of external systems.

### Q: Is core_shared production-ready?

**A**: No, it's a learning project. Use Django ORM for production applications.

### Q: When should I use core_shared?

**A**: For learning purposes, understanding patterns, or simple read operations. Not for production.

### Q: Can I extend core_shared?

**A**: Yes! That's a great learning exercise. Try implementing CRUD operations or adding new features.

### Q: How do I test with core_shared?

**A**: Create mock adapters that implement the port interface. This is one of the benefits of Hexagonal Architecture.

## Next Steps

After completing this learning path:

1. **Apply Concepts**: Use what you learned in your own projects
2. **Extend**: Try implementing missing features (CRUD operations)
3. **Share**: Document your learnings and share with others
4. **Contribute**: Improve the library or documentation

## Feedback

This is a learning project. If you have:
- Questions about concepts
- Suggestions for improvements
- Found bugs or issues
- Want to contribute

Feel free to reach out or contribute!

---

**Remember**: The goal is learning, not production use. Use this project to understand patterns, then apply them appropriately in your own projects.


