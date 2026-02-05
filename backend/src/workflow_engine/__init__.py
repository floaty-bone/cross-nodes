# backend/src/workflow_engine/__init__.py
"""
Workflow DAG Execution Engine

A token-based workflow execution engine for building and executing
Directed Acyclic Graph (DAG) workflows with asynchronous support.

Core Components:
    - Node: Base class for workflow nodes
    - ExecutionToken: Carries data through the workflow
    - WorkflowGraph: Manages the DAG structure
    - WorkflowExecutionEngine: Orchestrates workflow execution

Example:
    ```python
    import asyncio
    from workflow import Node, WorkflowGraph, WorkflowExecutionEngine
    
    class MyNode(Node):
        async def _execute(self, token, context):
            return [{"result": "processed"}]
        
        def validate_configuration(self):
            return []
    
    async def main():
        graph = WorkflowGraph()
        node = MyNode(name="MyNode")
        graph.add_node(node)
        
        engine = WorkflowExecutionEngine()
        output = await engine.execute_workflow(graph)
        print(output.status)
    
    asyncio.run(main())
    ```
"""

# Core base classes and enums
from .node_base import (
    Node,
    NodeStatus,
    ExecutionToken,
    NodeExecutionContext,
    NodeMetadata,
)

# Workflow management
from .workflow_engine import (
    WorkflowGraph,
    WorkflowExecutionEngine,
    WorkflowStatus,
    WorkflowOutput,
)

# Version info
__version__ = "0.1.0"
__author__ = "Your Name"

# Define public API
__all__ = [
    # Base classes
    "Node",
    "ExecutionToken",
    "NodeExecutionContext",
    "NodeMetadata",
    
    # Enums
    "NodeStatus",
    "WorkflowStatus",
    
    # Workflow components
    "WorkflowGraph",
    "WorkflowExecutionEngine",
    "WorkflowOutput",
]

