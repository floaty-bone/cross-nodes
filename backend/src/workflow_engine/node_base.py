# backend/src/workflow_engine/node_base.py
import uuid
import asyncio
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Set, Callable, Union
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
import logging


class NodeStatus(Enum):
    """Enumeration of possible node execution states."""
    PENDING = "pending"
    READY = "ready" 
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    WAITING = "waiting"


class ExecutionToken:
    """Represents an execution token moving through the workflow graph."""
    
    def __init__(self, workflow_id: str, initial_data: Optional[List[Dict[str, Any]]]= None): 
        self.id = str(uuid.uuid4())
        self.workflow_id = workflow_id
        self.initial_data = initial_data or [] 
        self.created_at = datetime.now()
        self.path_history: List[str] = []  # Track which nodes this token has visited
        
        # NEW: Track progressive outputs from all visited nodes
        self.progressive_outputs: Dict[str, Any] = {}  # node_id -> output
        self.output_chain: List[Dict[str, Any]] = []   # Ordered list of all outputs
    
    def clone(self) -> 'ExecutionToken':
        """Create a copy of this token for parallel execution branches."""
        cloned = ExecutionToken(self.workflow_id, self.initial_data.copy())
        cloned.path_history = self.path_history.copy()
        # Copy progressive outputs
        cloned.progressive_outputs = self.progressive_outputs.copy()
        cloned.output_chain = self.output_chain.copy()
        return cloned
    
    def add_node_output(self, node_id: str, node_name: str, output: Any):
        """Add a node's output to the progressive chain."""
        output_entry = {
            'node_id': node_id,
            'node_name': node_name,
            'output': output,
            'timestamp': datetime.now().isoformat(),
            'position_in_chain': len(self.output_chain)
        }
        
        self.progressive_outputs[node_id] = output
        self.output_chain.append(output_entry)
    
    def get_output_from_node(self, node_id: str) -> Optional[Any]:
        """Get output from a specific node in the path."""
        return self.progressive_outputs.get(node_id)
    
    def get_outputs_from_nodes(self, node_ids: List[str]) -> Dict[str, Any]:
        """Get outputs from multiple specific nodes."""
        return {node_id: self.progressive_outputs.get(node_id) 
                for node_id in node_ids if node_id in self.progressive_outputs}
    
    def get_all_previous_outputs(self) -> List[Dict[str, Any]]:
        """Get all outputs in the order they were generated."""
        return self.output_chain.copy()


@dataclass
class NodeMetadata:
    """Metadata associated with a node."""
    name: str
    description: Optional[str] = None
    tags: Set[str] = field(default_factory=set)
    timeout_seconds: Optional[int] = None
    retry_count: int = 0
    max_retries: int = 0
    created_at: datetime = field(default_factory=datetime.now)
    custom_properties: Dict[str, Any] = field(default_factory=dict)


class NodeExecutionContext:
    """Context information available during node execution."""
    
    def __init__(self, workflow_id: str, workflow_context: Dict[str, Any]):
        self.workflow_id = workflow_id
        self.workflow_context = workflow_context  # Shared workflow state
        self.execution_start_time: Optional[datetime] = None
        self.execution_end_time: Optional[datetime] = None
        self.logger = logging.getLogger(f"workflow.{workflow_id}")
    
    @property
    def execution_duration(self) -> Optional[float]:
        """Returns execution duration in seconds if both start and end times are set."""
        if self.execution_start_time and self.execution_end_time:
            return (self.execution_end_time - self.execution_start_time).total_seconds()
        return None


class Node(ABC):
    """
    Abstract base class for all nodes in the workflow DAG.
    
    This class provides the fundamental structure and interface that all
    specialized nodes must implement. It handles:
    - Node identification and metadata
    - Graph connectivity (inputs/outputs)
    - Execution state management
    - Token processing
    - Error handling and retries
    - Async execution support
    """
    
    def __init__(
        self, 
        node_id: Optional[str] = None,
        name: Optional[str] = None,
        description: Optional[str] = None,
        timeout_seconds: Optional[int] = None,
        max_retries: int = 0,
        tags: Optional[Set[str]] = None
    ):
        # Core identification
        self.node_id = node_id or str(uuid.uuid4())
        self.node_type = self.__class__.__name__
        
        # Metadata
        self.metadata = NodeMetadata(
            name=name or f"{self.node_type}_{self.node_id[:8]}",
            description=description,
            tags=tags or set(),
            timeout_seconds=timeout_seconds,
            max_retries=max_retries
        )
        
        # Graph connectivity
        self._input_nodes: Set['Node'] = set()
        self._output_nodes: Set['Node'] = set()
        
        # Execution state
        self.status = NodeStatus.PENDING
        self._execution_context: Optional[NodeExecutionContext] = None
        self._output: List[Dict[str, Any]] = []
        self._input: List[Dict[str, Any]] = []
        self._error: Optional[Exception] = None
        
        # Concurrency control
        self._execution_lock = asyncio.Lock()
        self._pending_tokens: List[ExecutionToken] = []
        
        # Event callbacks
        self._on_start_callbacks: List[Callable] = []
        self._on_complete_callbacks: List[Callable] = []
        self._on_error_callbacks: List[Callable] = []
    
    #============ getters =============

    def get_last_execution(self) -> Optional[Dict[str, Any]]:
        """Get the last execution input/output."""
        if not self._execution_context:
            return None
        
        return {
            'node_id': self.node_id,
            'node_name': self.metadata.name,
            'status': self.status.value,
            'input': self._input,  # You need to store this
            'output': self._output,
            'execution_time': self._execution_context.execution_duration,
            'timestamp': self._execution_context.execution_end_time
        }

    # ============= ABSTRACT METHODS =============
    
    @abstractmethod
    async def _execute(self, token: ExecutionToken, context: NodeExecutionContext) -> List[Dict[str, Any]]:
        """
        Core execution logic that must be implemented by all node types.
        
        Args:
            token: The execution token containing input data
            context: Execution context with workflow state and utilities
            
        Returns:
            The output of the node's processing the return is preferably a list of  dictionaries 
            
        Raises:
            Exception: Any execution error that should halt this node's processing
        """
        pass
    
    @abstractmethod
    def validate_configuration(self) -> List[str]:
        """
        Validate the node's configuration and return any error messages.
        
        Returns:
            List of validation error messages (empty if valid)
        """
        pass
    
    # ============= GRAPH CONNECTIVITY =============
    
    def add_input(self, node: 'Node') -> 'Node':
        """Add an input node connection."""
        self._input_nodes.add(node)
        node._output_nodes.add(self)
        return self
    
    def add_output(self, node: 'Node') -> 'Node':
        """Add an output node connection."""
        self._output_nodes.add(node)
        node._input_nodes.add(self)
        return self
    
    def remove_input(self, node: 'Node') -> 'Node':
        """Remove an input node connection."""
        self._input_nodes.discard(node)
        node._output_nodes.discard(self)
        return self
    
    def remove_output(self, node: 'Node') -> 'Node':
        """Remove an output node connection."""
        self._output_nodes.discard(node)
        node._input_nodes.discard(self)
        return self
    
    @property
    def input_nodes(self) -> Set['Node']:
        """Get all input nodes."""
        return self._input_nodes.copy()
    
    @property
    def output_nodes(self) -> Set['Node']:
        """Get all output nodes."""
        return self._output_nodes.copy()
    
    @property
    def is_start_node(self) -> bool:
        """Check if this node has no input connections."""
        return len(self._input_nodes) == 0
    
    @property
    def is_end_node(self) -> bool:
        """Check if this node has no output connections."""
        return len(self._output_nodes) == 0
    
    # ============= EXECUTION INTERFACE =============
    
    async def execute(self, token: ExecutionToken, context: NodeExecutionContext) -> List[ExecutionToken]:
        """
        Main execution entry point with error handling, retries, and state management.
        
        Args:
            token: Input execution token
            context: Execution context
            
        Returns:
            List of output tokens to be sent to connected nodes
        """
        async with self._execution_lock:
            # Record token path
            token.path_history.append(self.node_id)
            #record input for auditing
            self._input= token.output_chain.copy()
            # Set execution context
            self._execution_context = context
            context.execution_start_time = datetime.now()
            
            # Execute with retry logic
            for attempt in range(self.metadata.max_retries + 1):
                try:
                    # Update status
                    self.status = NodeStatus.RUNNING
                    await self._trigger_callbacks(self._on_start_callbacks, token, context)
                    
                    # Execute core logic with timeout
                    if self.metadata.timeout_seconds:
                        output = await asyncio.wait_for(
                            self._execute(token, context),
                            timeout=self.metadata.timeout_seconds
                        )
                    else:
                        output = await self._execute(token, context)
                    
                    # Handle success
                    self._output = output
                    self.status = NodeStatus.COMPLETED
                    context.execution_end_time = datetime.now()
                    
                    await self._trigger_callbacks(self._on_complete_callbacks, token, context)
                    
                    # Generate output tokens
                    return await self._generate_output_tokens(token, output, context)
                    
                except asyncio.TimeoutError as e:
                    error_msg = f"Node {self.node_id} timed out after {self.metadata.timeout_seconds}s"
                    context.logger.error(error_msg)
                    self._error = TimeoutError(error_msg)
                    
                except Exception as e:
                    self._error = e
                    self.metadata.retry_count = attempt
                    
                    context.logger.error(f"Node {self.node_id} execution failed (attempt {attempt + 1}): {str(e)}")
                    
                    if attempt < self.metadata.max_retries:
                        context.logger.info(f"Retrying node {self.node_id} (attempt {attempt + 2})")
                        await asyncio.sleep(min(2 ** attempt, 30))  # Exponential backoff
                        continue
                    
                    # All retries exhausted
                    self.status = NodeStatus.FAILED
                    context.execution_end_time = datetime.now()
                    await self._trigger_callbacks(self._on_error_callbacks, token, context)
                    raise self._error
    
    async def _generate_output_tokens(
        self, 
        input_token: ExecutionToken, 
        output: Any,
        context: NodeExecutionContext
    ) -> List[ExecutionToken]:
        """
        Generate output tokens based on execution output.
        Now accumulates progressive outputs from all visited nodes.
        """
        output_token = input_token.clone()
        
        # Add current node's output to the progressive chain
        output_token.add_node_output(self.node_id, self.metadata.name, output)
        
        return [output_token]
    
    # ============= STATE MANAGEMENT =============
    
    def reset(self):
        """Reset the node to its initial state."""
        self.status = NodeStatus.PENDING
        self._output = None
        self._input = None
        self._error = None
        self._execution_context = None
        self.metadata.retry_count = 0
        self._pending_tokens.clear()
        
    def cancel(self):
        """Cancel the node's execution."""
        self.status = NodeStatus.CANCELLED
    
    # ============= EVENT CALLBACKS =============
    
    def on_start(self, callback: Callable[['Node', ExecutionToken, NodeExecutionContext], None]):
        """Register a callback to be called when node execution starts."""
        self._on_start_callbacks.append(callback)
        return self
    
    def on_complete(self, callback: Callable[['Node', ExecutionToken, NodeExecutionContext], None]):
        """Register a callback to be called when node execution completes successfully."""
        self._on_complete_callbacks.append(callback)
        return self
    
    def on_error(self, callback: Callable[['Node', ExecutionToken, NodeExecutionContext, Exception], None]):
        """Register a callback to be called when node execution fails."""
        self._on_error_callbacks.append(callback)
        return self
    
    async def _trigger_callbacks(self, callbacks: List[Callable], token: ExecutionToken, context: NodeExecutionContext):
        """Trigger all callbacks in the given list."""
        for callback in callbacks:
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(self, token, context)
                else:
                    callback(self, token, context)
            except Exception as e:
                context.logger.warning(f"Callback error in node {self.node_id}: {str(e)}")
    
    # ============= UTILITY METHODS =============
    
    def get_execution_summary(self) -> Dict[str, Any]:
        """Get a summary of the node's execution state and outputs."""
        return {
            'node_id': self.node_id,
            'node_type': self.node_type,
            'name': self.metadata.name,
            'status': self.status.value,
            'retry_count': self.metadata.retry_count,
            'execution_duration': self._execution_context.execution_duration if self._execution_context else None,
            'has_output': self._output is not None,
            'has_error': self._error is not None,
            'error_message': str(self._error) if self._error else None,
            'input_count': len(self._input_nodes),
            'output_count': len(self._output_nodes)
        }
    
    
    def __repr__(self) -> str:
        return f"{self.node_type}(id={self.node_id[:8]}, name={self.metadata.name}, status={self.status.value})"
    
    def __str__(self) -> str:
        return f"{self.metadata.name} [{self.node_type}]"