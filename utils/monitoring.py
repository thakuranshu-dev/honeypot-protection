"""
Production monitoring and logging utilities
"""
import logging
import json
from datetime import datetime
from functools import wraps
import time

# Configure structured logging
class JSONFormatter(logging.Formatter):
    """JSON formatter for structured logging."""
    
    def format(self, record):
        log_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }
        
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)
        
        return json.dumps(log_data)

def get_logger(name: str) -> logging.Logger:
    """Get configured logger."""
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(JSONFormatter())
        logger.addHandler(handler)
    
    return logger

def log_api_call(f):
    """Decorator to log API calls with timing."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        logger = get_logger(f.__module__)
        start_time = time.time()
        
        try:
            result = f(*args, **kwargs)
            duration = time.time() - start_time
            
            logger.info(f"API call completed: {f.__name__} ({duration:.3f}s)")
            return result
        except Exception as e:
            duration = time.time() - start_time
            logger.error(f"API call failed: {f.__name__} ({duration:.3f}s) - {str(e)}")
            raise
    
    return wrapper

class PerformanceMetrics:
    """Track system performance metrics."""
    
    metrics = {}
    
    @classmethod
    def record_metric(cls, key: str, value: float):
        """Record a metric."""
        if key not in cls.metrics:
            cls.metrics[key] = []
        cls.metrics[key].append(value)
    
    @classmethod
    def get_average(cls, key: str) -> float:
        """Get average of a metric."""
        if key not in cls.metrics or not cls.metrics[key]:
            return 0.0
        return sum(cls.metrics[key]) / len(cls.metrics[key])
    
    @classmethod
    def get_metrics_summary(cls) -> dict:
        """Get summary of all metrics."""
        summary = {}
        for key, values in cls.metrics.items():
            if values:
                summary[key] = {
                    'average': sum(values) / len(values),
                    'min': min(values),
                    'max': max(values),
                    'count': len(values)
                }
        return summary
