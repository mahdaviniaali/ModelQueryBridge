# Architecture Documentation

## Overview

`core_shared` follows **Hexagonal Architecture** (also known as **Ports & Adapters**), a software architectural pattern that aims to create loosely coupled application components that can be easily tested, maintained, and adapted to changes in external systems.

## Hexagonal Architecture Explained

Hexagonal Architecture separates the application into distinct layers:

1. **Application Core** (Domain/Use Cases): Contains business logic
2. **Ports** (Interfaces): Define contracts for interactions
3. **Adapters** (Implementations): Connect the core to external systems

The "hexagon" represents the application core, which is independent of external concerns like databases, APIs, or UI frameworks.

## Architecture Diagram

```mermaid
graph TB
    subgraph Application["Application Layer"]
        UseCase[Use Cases / Business Logic]
    end
    
    subgraph Ports["Ports Layer (Interfaces)"]
        Port[ModelAdapterPort<br/>Interface Definition]
    end
    
    subgraph Adapters["Adapters Layer (Implementations)"]
        Adapter[SpecificModelAdapter<br/>Django Implementation]
        SerializerAdapter[SerializerAdapter<br/>DRF Implementation]
    end
    
    subgraph Repositories["Repositories Layer"]
        Repo[ModelAdapterRepo<br/>Abstract Base Class]
    end
    
    subgraph Infrastructure["Infrastructure Layer"]
        OptionsMgr[OptionsManager<br/>Query Options]
        QuerySetMgr[OptionsQuerySetManager<br/>QuerySet Extension]
        Config[Config<br/>Model Registry]
    end
    
    subgraph External["External Systems"]
        DjangoORM[Django ORM]
        Database[(Database)]
    end
    
    UseCase -->|uses| Port
    Port -.->|implements| Adapter
    Adapter -->|extends| Repo
    Repo -->|uses| OptionsMgr
    Repo -->|uses| QuerySetMgr
    Repo -->|uses| Config
    Adapter -->|queries| DjangoORM
    DjangoORM -->|connects| Database
    
    style Port fill:#e1f5ff
    style Adapter fill:#fff4e1
    style Repo fill:#f0f0f0
    style Infrastructure fill:#e8f5e9
```

## Layer Breakdown

### 1. Ports (Interfaces) - `shared_ports/`

**Purpose**: Define contracts (interfaces) that the application core depends on.

**Location**: `shared_ports/model_adapter_port.py`

**Key Component**: `ModelAdapterPort`

```python
class ModelAdapterPort(ABC):
    """Interface defining the contract for model adapters"""
    
    @abstractmethod
    def get_data(self, filters: Optional[Dict[str, Any]] = None) -> Any:
        """Retrieve data with applied options and filters"""
        pass
    
    @abstractmethod
    def create_model(self, model_name: str) -> Any:
        """Create a new model instance"""
        pass
    
    # ... other methods
```

**Benefits**:
- **Decoupling**: Application doesn't depend on specific implementations
- **Testability**: Easy to create mock implementations
- **Flexibility**: Can swap implementations without changing core logic

### 2. Adapters (Implementations) - `infrastructure/adapters/`

**Purpose**: Implement the ports using specific technologies (Django ORM, DRF, etc.)

**Location**: `infrastructure/adapters/`

**Key Components**:

#### `SpecificModelAdapter`
- Implements `ModelAdapterPort`
- Uses Django ORM for data access
- Applies query optimizations

#### `SerializerAdapter`
- Implements serialization logic
- Works with DRF serializers

**Benefits**:
- **Technology Independence**: Can change ORM without affecting core
- **Multiple Implementations**: Can have different adapters for different needs
- **Isolation**: External changes don't affect application core

### 3. Repositories (Abstract Base) - `infrastructure/repositories/`

**Purpose**: Provide common functionality shared by adapters

**Location**: `infrastructure/repositories/model_adapter_repo.py`

**Key Component**: `ModelAdapterRepo`

```python
class ModelAdapterRepo(ABC):
    """Abstract base class for model adapters"""
    
    # Common functionality shared by all adapters
```

**Benefits**:
- **Code Reuse**: Shared logic in one place
- **Consistency**: Ensures all adapters follow same patterns
- **Extensibility**: Easy to add new adapters

### 4. Infrastructure - `infrastructure/`

**Purpose**: Provide supporting infrastructure components

**Key Components**:

#### `OptionsManager`
- Manages query optimization options
- Handles field selection/exclusion
- Manages nested relationships

#### `OptionsQuerySetManager`
- Extends Django QuerySet
- Applies optimizations (select_related, prefetch_related)
- Manages field selection

#### `Config` (Model Registry)
- Centralized model registration
- Type-safe model retrieval
- Singleton pattern

## Data Flow

### Query Execution Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Port as ModelAdapterPort
    participant Adapter as SpecificModelAdapter
    participant Options as OptionsManager
    participant QS as OptionsQuerySetManager
    participant Config as Config Registry
    participant ORM as Django ORM
    participant DB as Database
    
    App->>Port: get_data(filters)
    Port->>Adapter: get_data(filters)
    Adapter->>Config: get_model(app, model)
    Config-->>Adapter: Model Class
    Adapter->>Options: from_dict(options)
    Options-->>Adapter: OptionsManager
    Adapter->>QS: with_options(options)
    QS->>ORM: select_related(...)
    QS->>ORM: prefetch_related(...)
    QS->>ORM: only(...) / defer(...)
    QS->>ORM: filter(**filters)
    ORM->>DB: SQL Query
    DB-->>ORM: Results
    ORM-->>QS: QuerySet
    QS-->>Adapter: Optimized QuerySet
    Adapter-->>Port: QuerySet
    Port-->>App: QuerySet
```

### Initialization Flow

```mermaid
sequenceDiagram
    participant User as User Code
    participant Adapter as SpecificModelAdapter
    participant Options as OptionsManager
    participant Config as Config Registry
    
    User->>Adapter: SpecificModelAdapter(app, model, options)
    Adapter->>Options: from_dict(options)
    Options-->>Adapter: OptionsManager instance
    Adapter->>Config: get_model(app, model)
    Config-->>Adapter: Model Class
    Adapter-->>User: Adapter instance ready
```

## Design Decisions

### 1. Why Hexagonal Architecture?

**Decision**: Use Hexagonal Architecture for separation of concerns

**Rationale**:
- **Testability**: Easy to mock dependencies
- **Flexibility**: Can swap implementations (e.g., different ORM)
- **Maintainability**: Clear separation of concerns
- **Learning**: Good pattern to understand architectural principles

**Trade-offs**:
- **Complexity**: More layers than direct ORM usage
- **Overhead**: Additional abstraction layer
- **Learning Curve**: Requires understanding of patterns

### 2. Why Ports & Adapters?

**Decision**: Define interfaces (Ports) and implementations (Adapters)

**Rationale**:
- **Dependency Inversion**: Depend on abstractions, not concretions
- **Multiple Implementations**: Can have different adapters
- **Testing**: Easy to create test doubles

**Trade-offs**:
- **Boilerplate**: More code than direct usage
- **Indirection**: Additional layer of abstraction

### 3. Why OptionsManager?

**Decision**: Separate query options into a dedicated manager

**Rationale**:
- **Reusability**: Options can be reused across adapters
- **Validation**: Centralized validation logic
- **Clarity**: Clear separation of concerns

**Trade-offs**:
- **Complexity**: Additional class to understand
- **Overhead**: Small performance overhead

### 4. Why Config Registry?

**Decision**: Centralized model registry instead of direct imports

**Rationale**:
- **Type Safety**: Centralized registration ensures models exist
- **Flexibility**: Can swap models at runtime (theoretical)
- **Discovery**: Single source of truth for models

**Trade-offs**:
- **Manual Registration**: Must register models manually
- **Overhead**: Additional registration step
- **Complexity**: More setup required

## Trade-offs

### Advantages

1. **Separation of Concerns**
   - Clear boundaries between layers
   - Easy to understand and maintain

2. **Testability**
   - Easy to mock dependencies
   - Can test business logic independently

3. **Flexibility**
   - Can swap implementations
   - Technology-independent core

4. **Learning Value**
   - Great for understanding patterns
   - Educational resource

### Disadvantages

1. **Complexity**
   - More layers than direct ORM usage
   - Steeper learning curve

2. **Overhead**
   - Additional abstraction layers
   - More code to maintain

3. **Limited Features**
   - CRUD incomplete
   - No support for complex queries

4. **Not Production-Ready**
   - Missing features
   - Limited use cases

## Comparison with Other Architectures

### vs. Direct Django ORM

| Aspect | core_shared | Direct Django ORM |
|--------|-------------|-------------------|
| **Complexity** | Higher | Lower |
| **Flexibility** | Higher | Lower |
| **Performance** | Similar | Similar |
| **Learning Curve** | Steeper | Gentler |
| **Use Cases** | Limited | Unlimited |
| **Production Ready** | No | Yes |

### vs. Repository Pattern (Simple)

| Aspect | core_shared | Simple Repository |
|--------|-------------|-------------------|
| **Architecture** | Hexagonal | Layered |
| **Abstraction** | High | Medium |
| **Complexity** | High | Medium |
| **CRUD Support** | Partial | Full |
| **Learning Value** | High | Medium |

## Best Practices

### 1. Port Definition

- Define clear contracts
- Use type hints
- Document expected behavior
- Keep interfaces focused

### 2. Adapter Implementation

- Implement ports completely
- Handle errors gracefully
- Log important operations
- Validate inputs

### 3. Options Management

- Use declarative options
- Validate options early
- Provide sensible defaults
- Document option structure

### 4. Model Registration

- Register models in `AppConfig.ready()`
- Use app name consistently
- Handle registration errors
- Log registration activities

## Future Improvements

1. **Complete CRUD**
   - Implement `create_model()`
   - Implement `update_model()`
   - Implement `delete_model()`

2. **Multi-Model Support**
   - Support multiple models per adapter
   - Handle relationships across models

3. **Auto-Discovery**
   - Automatically discover models
   - Reduce manual registration

4. **Advanced Queries**
   - Support `annotate()`
   - Support `aggregate()`
   - Support complex queries

5. **Transaction Management**
   - Built-in transaction support
   - Unit of Work pattern

## Conclusion

`core_shared` demonstrates Hexagonal Architecture principles in a Django context. While it has limitations and is not production-ready, it serves as an excellent learning resource for understanding:

- Architectural patterns
- Query optimization
- Abstraction layers
- Design principles

Use it to learn, not for production applications.


