# workflow_engine/node_registry.py
from typing import Dict, Type, Set,List,Any
from .node_base import Node
from .workflow_engine import ExecutionToken,NodeExecutionContext

class NodeRegistry:
    """Central registry for all available node types."""
    
    _registry: Dict[str, Type[Node]] = {}
    
    @classmethod
    def register(cls, node_class: Type[Node]) -> Type[Node]:
        """Decorator to register a node type."""
        node_type = node_class.__name__
        cls._registry[node_type] = node_class
        return node_class
    
    @classmethod
    def get_node_class(cls, node_type: str) -> Type[Node]:
        """Get node class by type name."""
        if node_type not in cls._registry:
            raise ValueError(f"Unknown node type: {node_type}")
        return cls._registry[node_type]
    
    @classmethod
    def get_all_types(cls) -> Set[str]:
        """Get all registered node types."""
        return set(cls._registry.keys())
    
    @classmethod
    def is_valid_type(cls, node_type: str) -> bool:
        """Check if a node type is registered."""
        return node_type in cls._registry




# Node 1: Input node
@NodeRegistry.register
class InputNode(Node):
    def __init__(self, initial_value: int):
        super().__init__(name="Input")
        self.initial_value = initial_value
    
    async def _execute(self, token: ExecutionToken, context: NodeExecutionContext) -> List[Dict[str, Any]]:
        return [{"value": self.initial_value}]
    
    def validate_configuration(self) -> List[str]:
        return []

# Node 2: Multiply by 4
@NodeRegistry.register
class MultiplyNode(Node):
    async def _execute(self, token: ExecutionToken, context: NodeExecutionContext) -> List[Dict[str, Any]]:
        prev_output = token.get_all_previous_outputs()[-1]["output"][0]
        value = prev_output["value"] * 4
        return [{"value": value}]
    
    def validate_configuration(self) -> List[str]:
        return []

# Node 3: Add 2
@NodeRegistry.register
class AddNode(Node):
    async def _execute(self, token: ExecutionToken, context: NodeExecutionContext) -> List[Dict[str, Any]]:
        prev_output = token.get_all_previous_outputs()[-1]["output"][0]
        value = prev_output["value"] + 2
        return [{"value": value}]
    
    def validate_configuration(self) -> List[str]:
        return []

# Node 4: Subtract 3
@NodeRegistry.register
class SubtractNode(Node):
    async def _execute(self, token: ExecutionToken, context: NodeExecutionContext) -> List[Dict[str, Any]]:
        prev_output = token.get_all_previous_outputs()[-1]["output"][0]
        value = prev_output["value"] - 3
        return [{"value": value}]
    
    def validate_configuration(self) -> List[str]:
        return []