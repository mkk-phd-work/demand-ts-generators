# Architecture and Design

## Overview

The `demand-ts-generators` library provides a flexible and extensible framework for generating synthetic time series data for demand forecasting applications. The architecture is designed around a base abstraction with specialized generators for different use cases.

## Core Abstractions

### BaseGenerator

The `BaseGenerator` is the abstract base class that defines the common interface for all generators in the library.

**Key responsibilities:**
- Random seed management for reproducibility
- Common configuration interface
- Abstract `generate()` method that all generators must implement

```python
class BaseGenerator(ABC):
    def __init__(self, seed: Optional[int] = None):
        """Initialize with optional random seed"""
        
    @abstractmethod
    def generate(self, **kwargs) -> pd.DataFrame:
        """Generate synthetic time series data"""
        
    def set_seed(self, seed: int) -> None:
        """Update the random seed"""
        
    def get_config(self) -> Dict[str, Any]:
        """Get generator configuration"""
```

**Design principles:**
- All generators share a consistent interface
- Random state is managed internally for reproducibility
- Configuration is accessible and serializable

## Generator Types

### 1. SingleSeriesGenerator

Generates a single independent time series with configurable characteristics.

**Use cases:**
- Basic demand forecasting scenarios
- Testing and prototyping
- Single product/location forecasting

**Key features:**
- Configurable length and frequency
- Support for trend, seasonality, and noise (to be implemented)
- Simple API for quick experimentation

### 2. MultiSeriesIndependentGenerator

Generates multiple time series that are independent of each other.

**Use cases:**
- Multiple products with independent demand patterns
- Different locations without shared factors
- Portfolio of unrelated items

**Key features:**
- Configurable number of series
- Each series can have different patterns (to be implemented)
- Efficient parallel generation

### 3. MultiSeriesDependentGenerator

Generates multiple time series with dependencies between them.

**Use cases:**
- Products with shared seasonality
- Complementary or substitute goods
- Supply chain relationships
- Cross-selling effects

**Key features:**
- Explicit dependency specification via graph structure
- Support for different dependency strengths (to be implemented)
- Lagged dependencies (to be implemented)
- Cycle detection for invalid dependencies

**Dependency graph:**
```
Series A → Series B  (B depends on A)
Series A → Series C  (C depends on A)
Series B → Series D  (D depends on B)
```

### 4. HierarchicalGroupedGenerator

Generates time series organized in a hierarchical structure with aggregation relationships.

**Use cases:**
- Retail: Region → Store → Product
- Manufacturing: Category → Subcategory → SKU
- Geography: Country → State → City
- Organizational: Division → Department → Team

**Key features:**
- Multi-level hierarchy definition
- Configurable nodes per level
- Aggregation consistency (bottom-up/top-down)
- Support for temporal hierarchies (to be implemented)

**Example hierarchy:**
```
                    Total
                  /   |   \
           Region1 Region2 Region3
            /  \     /  \     /  \
        Store1 Store2 ...  Store6
         /|\    /|\         /|\
      Products Products  Products
```

### 5. ExogenousFactorsGenerator

Generates external factors that can influence demand patterns.

**Use cases:**
- Modeling impact of promotions and marketing campaigns
- Weather and climate effects on demand
- Economic indicators influence
- Holiday and seasonal events
- Competitor activity
- Social media buzz and sentiment

**Key features:**
- Multiple factor types: promotions, holidays, temperature, economic indicators, weather, competitor activity, social media
- Binary indicators for discrete events (promotions, holidays)
- Continuous factors with realistic patterns (temperature with seasonality, economic trends)
- Customizable probabilities and parameters
- Can be incorporated into demand generation via weights

**Supported factor types:**
```python
# Binary factors (0/1)
- promotion: Binary indicator for promotional periods
- holiday: Binary indicator for holidays

# Continuous factors
- temperature: Seasonal temperature patterns
- economic_index: Economic indicators with trend and noise
- weather_impact: Weather impact score (0-1)
- competitor_activity: Competitor activity level (0-1)
- social_media_buzz: Social media activity with occasional spikes
```

**Integration with demand generators:**
Exogenous factors can be passed to generators (currently SingleSeriesGenerator) to influence demand:
```python
exog_gen = ExogenousFactorsGenerator(seed=42, length=365)
exog_factors = exog_gen.generate()

demand_gen = SingleSeriesGenerator(seed=42, length=365)
demand = demand_gen.generate(
    exogenous_factors=exog_factors,
    exog_weights={'promotion': 1.5, 'holiday': 1.2}
)
```

## Data Patterns

The library supports generation of common demand patterns:

### Trend
- Linear trends (growth/decline)
- Non-linear trends
- Multiple trend changes

### Seasonality
- Daily, weekly, monthly, yearly cycles
- Multiple seasonal patterns
- Varying amplitude

### Noise
- White noise
- Autoregressive noise
- Heteroscedastic noise

### Special Events
- Promotions and campaigns
- Holidays and special occasions
- Structural breaks

### Exogenous Factors
- External variables that affect demand
- Can be binary (events) or continuous (measurements)
- Configurable impact weights
- Realistic patterns for each factor type

## Design Patterns

### 1. Strategy Pattern
Each generator implements a different strategy for time series generation while adhering to the `BaseGenerator` interface.

### 2. Template Method Pattern
`BaseGenerator` provides common functionality (seed management, configuration) while delegating generation logic to subclasses.

### 3. Builder Pattern (Future)
Complex generators may use builder pattern for step-by-step construction of time series with multiple components.

## Extension Points

The library is designed for extensibility:

### Adding New Generators

1. Inherit from `BaseGenerator`
2. Implement the `generate()` method
3. Override `get_config()` to include custom parameters
4. Add to package exports in `__init__.py`

Example:
```python
class CustomGenerator(BaseGenerator):
    def __init__(self, seed=None, custom_param=None):
        super().__init__(seed)
        self.custom_param = custom_param
    
    def generate(self, **kwargs) -> pd.DataFrame:
        # Custom generation logic
        pass
    
    def get_config(self):
        config = super().get_config()
        config['custom_param'] = self.custom_param
        return config
```

### Adding New Patterns

Patterns can be implemented as mixins or utility functions:
```python
class TrendMixin:
    def add_linear_trend(self, data, slope):
        # Add trend to data
        pass

class SeasonalityMixin:
    def add_seasonality(self, data, period, amplitude):
        # Add seasonal component
        pass
```

## Data Structures

### Time Series Format

Generated data uses pandas DataFrame with:
- **DatetimeIndex**: Temporal index
- **Columns**: Series values or hierarchy levels

Single series:
```python
              value
2020-01-01   10.5
2020-01-02   12.3
2020-01-03   11.8
```

Multi-series:
```python
            series_0  series_1  series_2
2020-01-01      10.5      15.2      8.9
2020-01-02      12.3      14.8      9.5
```

Hierarchical:
```python
    date        region  store  product  value
0   2020-01-01  r1      s1     p1      10.5
1   2020-01-01  r1      s1     p2      12.3
```

## Future Enhancements

### Short-term
- Implement trend, seasonality, and noise components
- Add more dependency types (lagged, non-linear)
- Improve hierarchical aggregation consistency
- Add validation utilities

### Long-term
- Support for intermittent demand patterns
- Integration with forecasting libraries
- Visualization utilities
- Performance optimization for large-scale generation
- Configuration file support (YAML/JSON)
- Pre-configured generators for common scenarios

## Performance Considerations

- **Vectorization**: Use numpy/pandas vectorized operations
- **Memory**: Generate large datasets in chunks
- **Parallelization**: Use multiprocessing for independent series
- **Caching**: Cache expensive computations when possible

## Testing Strategy

- **Unit tests**: Test each generator independently
- **Integration tests**: Test interactions between components
- **Property-based tests**: Verify statistical properties
- **Reproducibility tests**: Ensure same seed produces same output
- **Validation tests**: Check data constraints and relationships

## References

- Nike Inc. timeseries-generator: https://github.com/Nike-Inc/timeseries-generator
- Forecasting: Principles and Practice (Hyndman & Athanasopoulos)
- Hierarchical forecasting methods