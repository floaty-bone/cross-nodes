# backend/src/workflow_engine/workflow_engine.py
import asyncio
import uuid
from typing import Any, Dict, List, Set, Optional, Tuple
from collections import defaultdict, deque
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging

# Import the base classes from the previous artifact
from .node_base import Node, ExecutionToken, NodeExecutionContext, NodeStatus


class WorkflowStatus(Enum):
    """Workflow execution states."""
    PENDING = "pending"
    RUNNING = "running" 
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


@dataclass
class WorkflowOutput:
    """output of workflow execution."""
    workflow_id: str
    status: WorkflowStatus
    start_time: datetime
    end_time: Optional[datetime] = None
    output_tokens: List[ExecutionToken] = field(default_factory=list)
    node_outputs: Dict[str, Any] = field(default_factory=dict)
    execution_trace: List[str] = field(default_factory=list)
    error: Optional[Exception] = None
    
    @property
    def duration(self) -> Optional[float]:
        if self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return None


class WorkflowGraph:
    """
    Represents the DAG structure and provides graph operations.
    """
    
    def __init__(self):
        self.nodes: Dict[str, Node] = {}
        self._adjacency_list: Dict[str, Set[str]] = defaultdict(set)
        self._reverse_adjacency: Dict[str, Set[str]] = defaultdict(set)
    
    def add_node(self, node: Node) -> 'WorkflowGraph':
        """Add a node to the graph."""
        self.nodes[node.node_id] = node
        return self
    
    def remove_node(self, node_id: str) -> 'WorkflowGraph':
        """Remove a node and all its connections."""
        if node_id in self.nodes:
            node = self.nodes[node_id]
            # Remove all connections
            for input_node in list(node.input_nodes):
                self.remove_edge(input_node.node_id, node_id)
            for output_node in list(node.output_nodes):
                self.remove_edge(node_id, output_node.node_id)
            del self.nodes[node_id]
        return self
    
    def add_edge(self, from_node_id: str, to_node_id: str) -> 'WorkflowGraph':
        """Add an edge between two nodes."""
        if from_node_id in self.nodes and to_node_id in self.nodes:
            from_node = self.nodes[from_node_id]
            to_node = self.nodes[to_node_id]
            
            # Update node connections
            from_node.add_output(to_node)
            
            # Update adjacency lists
            self._adjacency_list[from_node_id].add(to_node_id)
            self._reverse_adjacency[to_node_id].add(from_node_id)
        return self
    
    def remove_edge(self, from_node_id: str, to_node_id: str) -> 'WorkflowGraph':
        """Remove an edge between two nodes."""
        if from_node_id in self.nodes and to_node_id in self.nodes:
            from_node = self.nodes[from_node_id]
            to_node = self.nodes[to_node_id]
            
            # Update node connections
            from_node.remove_output(to_node)
            
            # Update adjacency lists
            self._adjacency_list[from_node_id].discard(to_node_id)
            self._reverse_adjacency[to_node_id].discard(from_node_id)
        return self
    
    def get_start_nodes(self) -> List[Node]:
        """Get all nodes with no incoming edges (start nodes)."""
        return [node for node in self.nodes.values() if node.is_start_node]
    
    def get_end_nodes(self) -> List[Node]:
        """Get all nodes with no outgoing edges (end nodes)."""
        return [node for node in self.nodes.values() if node.is_end_node]
    
    def get_successors(self, node_id: str) -> List[str]:
        """Get immediate successor node IDs."""
        return list(self._adjacency_list.get(node_id, set()))
    
    def get_predecessors(self, node_id: str) -> List[str]:
        """Get immediate predecessor node IDs."""
        return list(self._reverse_adjacency.get(node_id, set()))
    
    def validate_dag(self) -> List[str]:
        """Validate that the graph is a proper DAG (no cycles).
        joining into one node is allowed a special join node class should be implemented to handle joining validate_dag should check that
         only join nodes can have multiple incoming edges . forking does not cause any issues though"
        """
        errors = []
        
        # Check for cycles using DFS
        visited = set()
        rec_stack = set()
        
        def has_cycle(node_id: str) -> bool:
            if node_id in rec_stack:
                return True
            if node_id in visited:
                return False
                
            visited.add(node_id)
            rec_stack.add(node_id)
            
            for successor in self._adjacency_list.get(node_id, []):
                if has_cycle(successor):
                    return True
                    
            rec_stack.remove(node_id)
            return False
        
        for node_id in self.nodes:
            if node_id not in visited:
                if has_cycle(node_id):
                    errors.append(f"Cycle detected involving node {node_id}")
                    break
        
        # Validate individual nodes
        for node in self.nodes.values():
            node_errors = node.validate_configuration()
            errors.extend([f"Node {node.node_id}: {error}" for error in node_errors])
        
        # Check for disconnected components (optional warning)
        start_nodes = self.get_start_nodes()
        if not start_nodes:
            errors.append("No start nodes found (nodes with no inputs)")
        
        return errors
    
    def topological_sort(self) -> List[str]:
        """Return nodes in topological order."""
        in_degree = {node_id: len(self.get_predecessors(node_id)) for node_id in self.nodes}
        queue = deque([node_id for node_id, degree in in_degree.items() if degree == 0])
        topo_order = []
        
        while queue:
            node_id = queue.popleft()
            topo_order.append(node_id)
            
            for successor in self.get_successors(node_id):
                in_degree[successor] -= 1
                if in_degree[successor] == 0:
                    queue.append(successor)
        
        return topo_order
    
    """graph representation in console for debugging """

    def print_graph_compact(self):
        """Print a compact representation of the graph."""
        if not self.nodes:
            print("Empty graph")
            return
        
        print("\nWorkflow Graph (Compact):")
        print("-" * 40)
        
        for node_id, node in self.nodes.items():
            successors = self.get_successors(node_id)
            if successors:
                successor_names = [self.nodes[s].metadata.name for s in successors]
                print(f"{node.metadata.name} → {', '.join(successor_names)}")
            else:
                print(f"{node.metadata.name} → (end)")
        
        print("-" * 40)

    def print_graph_detailed(self):
        """Print a detailed representation of the graph showing nodes and connections."""
        if not self.nodes:
            print("Empty graph")
            return
        
        print("\nWorkflow Graph (Detailed):")
        print("-" * 60)
        
        for node_id, node in self.nodes.items():
            print(f"Node: {node.metadata.name} [{node.node_type}]")
            print(f"  ID: {node_id[:8]}...")
            print(f"  Status: {node.status.value}")
            
            # Show incoming connections
            predecessors = self.get_predecessors(node_id)
            if predecessors:
                pred_names = [self.nodes[p].metadata.name for p in predecessors]
                print(f"  Inputs: {', '.join(pred_names)}")
            else:
                print(f"  Inputs: (none - START NODE)")
            
            # Show outgoing connections
            successors = self.get_successors(node_id)
            if successors:
                succ_names = [self.nodes[s].metadata.name for s in successors]
                print(f"  Outputs: {', '.join(succ_names)}")
            else:
                print(f"  Outputs: (none - END NODE)")
            
            print()
        
        print("-" * 60)


class WorkflowExecutionEngine:
    """
    Main execution engine that orchestrates token-based workflow execution.
    """
    
    def __init__(self, max_concurrent_nodes: int = 10):
        self.max_concurrent_nodes = max_concurrent_nodes
        self.logger = logging.getLogger(__name__)
    
    async def execute_workflow(
        self, 
        graph: WorkflowGraph, 
        initial_data: Optional[List[Dict[str, Any]]] = None,
        workflow_id: Optional[str] = None
    ) -> WorkflowOutput:
        """
        Execute a workflow graph using token-based execution.
        
        Args:
            graph: The workflow graph to execute
            initial_data: Initial data to inject into start tokens
            workflow_id: Optional workflow ID (generated if not provided)
            
        Returns:
            WorkflowOutput containing execution outputs and metadata
        """
        workflow_id = workflow_id or str(uuid.uuid4())
        start_time = datetime.now()
        
        # Validate graph
        validation_errors = graph.validate_dag()
        if validation_errors:
            return WorkflowOutput(
                workflow_id=workflow_id,
                status=WorkflowStatus.FAILED,
                start_time=start_time,
                end_time=datetime.now(),
                error=ValueError(f"Graph validation failed: {validation_errors}")
            )
        
        # Initialize workflow context
        workflow_context = {
            'workflow_id': workflow_id,
            'start_time': start_time,
            'initial_data': initial_data or [],
            'node_outputs': {},
            'execution_trace': []
        }
        
        execution_context = NodeExecutionContext(workflow_id, workflow_context)
        
        try:
            # Reset all nodes
            for node in graph.nodes.values():
                node.reset()
            
            # Execute workflow
            output = await self._execute_token_flow(graph, workflow_context, execution_context)
            
            return WorkflowOutput(
                workflow_id=workflow_id,
                status=WorkflowStatus.COMPLETED,
                start_time=start_time,
                end_time=datetime.now(),
                output_tokens=output['output_tokens'],
                node_outputs=output['node_outputs'],
                execution_trace=output['execution_trace']
            )
            
        except Exception as e:
            self.logger.error(f"Workflow {workflow_id} failed: {str(e)}")
            return WorkflowOutput(
                workflow_id=workflow_id,
                status=WorkflowStatus.FAILED,
                start_time=start_time,
                end_time=datetime.now(),
                error=e,
                node_outputs=workflow_context.get('node_outputs', {}),
                execution_trace=workflow_context.get('execution_trace', [])
            )
    
    async def _execute_token_flow(
        self, 
        graph: WorkflowGraph, 
        workflow_context: Dict[str, Any],
        execution_context: NodeExecutionContext
    ) -> Dict[str, Any]:
        """
        Core token-based execution logic.
        """
        # Initialize tokens at start nodes
        start_nodes = graph.get_start_nodes()
        if not start_nodes:
            raise ValueError("No start nodes found in workflow")
        
        # Create initial tokens
        active_tokens: Dict[str, List[ExecutionToken]] = defaultdict(list)
        for start_node in start_nodes:
            token = ExecutionToken(workflow_context['workflow_id'], workflow_context['initial_data'].copy())
            active_tokens[start_node.node_id].append(token)
        
        # Track completed nodes and final tokens
        completed_nodes = set()
        final_tokens = []
        
        # Execution loop - continue until no more tokens to process
        while active_tokens:
            # Get nodes that are ready to execute (have tokens and dependencies satisfied)
            ready_nodes = self._get_ready_nodes(graph, active_tokens, completed_nodes)
            
            if not ready_nodes:
                # Check if we're stuck (deadlock detection)
                if active_tokens:
                    stuck_nodes = list(active_tokens.keys())
                    raise RuntimeError(f"Workflow deadlock detected. Stuck nodes: {stuck_nodes}")
                break
            
            # Execute ready nodes concurrently (with concurrency limit)
            semaphore = asyncio.Semaphore(self.max_concurrent_nodes)
            tasks = []
            
            for node_id in ready_nodes:
                node = graph.nodes[node_id]
                node_tokens = active_tokens[node_id]
                
                # Create execution task for each token at this node
                for token in node_tokens:
                    task = self._execute_node_with_token(
                        semaphore, node, token, execution_context, workflow_context
                    )
                    tasks.append((node_id, token.id, task))
                
                # Remove tokens from active list (they're being processed)
                del active_tokens[node_id]
            
            # Wait for all tasks to complete
            execution_outputs = await asyncio.gather(*[task for _, _, task in tasks], return_exceptions=True)
            
            # Process outputs and propagate tokens
            for (node_id, token_id, _), output in zip(tasks, execution_outputs):
                if isinstance(output, Exception):
                    raise output
                
                node = graph.nodes[node_id]
                output_tokens = output
                
                # Mark node as completed for this token
                completed_nodes.add(node_id)
                workflow_context['execution_trace'].append(f"{node_id}:{token_id}")
                
                # Propagate tokens to successor nodes
                successors = graph.get_successors(node_id)
                if successors:
                    for successor_id in successors:
                        for output_token in output_tokens:
                            active_tokens[successor_id].append(output_token)
                else:
                    # End node - collect final tokens
                    final_tokens.extend(output_tokens)
        
        return {
            'output_tokens': final_tokens,
            'node_outputs': workflow_context['node_outputs'],
            'execution_trace': workflow_context['execution_trace']
        }
    
    async def _execute_node_with_token(
        self,
        semaphore: asyncio.Semaphore,
        node: Node,
        token: ExecutionToken,
        execution_context: NodeExecutionContext,
        workflow_context: Dict[str, Any]
    ) -> List[ExecutionToken]:
        """Execute a single node with a token, respecting concurrency limits."""
        async with semaphore:
            try:
                self.logger.debug(f"Executing node {node.node_id} with token {token.id}")
                output_tokens = await node.execute(token, execution_context)
                
                # Store node output in workflow context
                workflow_context['node_outputs'][node.node_id] = node._output
                
                return output_tokens
                
            except Exception as e:
                self.logger.error(f"Node {node.node_id} execution failed: {str(e)}")
                raise
    
    def _get_ready_nodes(
        self, 
        graph: WorkflowGraph, 
        active_tokens: Dict[str, List[ExecutionToken]], 
        completed_nodes: Set[str]
    ) -> List[str]:
        """
        Get nodes that are ready to execute (have tokens and all dependencies satisfied).
        """
        ready_nodes = []
        
        for node_id, tokens in active_tokens.items():
            if not tokens:
                continue
                
            node = graph.nodes[node_id]
            
            # Check if node is ready (simple case: has tokens)
            # For more complex nodes (like Join nodes), you'd override this logic
            # in specialized node classes
            ready_nodes.append(node_id)
        
        return ready_nodes


#============ usage example ============



# Node 1: Input node
class InputNode(Node):
    def __init__(self, initial_value: int):
        super().__init__(name="Input")
        self.initial_value = initial_value
    
    async def _execute(self, token: ExecutionToken, context: NodeExecutionContext) -> List[Dict[str, Any]]:
        return [{"value": self.initial_value}]
    
    def validate_configuration(self) -> List[str]:
        return []

# Node 2: Multiply by 4
class MultiplyNode(Node):
    async def _execute(self, token: ExecutionToken, context: NodeExecutionContext) -> List[Dict[str, Any]]:
        prev_output = token.get_all_previous_outputs()[-1]["output"][0]
        value = prev_output["value"] * 4
        return [{"value": value}]
    
    def validate_configuration(self) -> List[str]:
        return []

# Node 3: Add 2
class AddNode(Node):
    async def _execute(self, token: ExecutionToken, context: NodeExecutionContext) -> List[Dict[str, Any]]:
        prev_output = token.get_all_previous_outputs()[-1]["output"][0]
        value = prev_output["value"] + 2
        return [{"value": value}]
    
    def validate_configuration(self) -> List[str]:
        return []

# Node 4: Subtract 3
class SubtractNode(Node):
    async def _execute(self, token: ExecutionToken, context: NodeExecutionContext) -> List[Dict[str, Any]]:
        prev_output = token.get_all_previous_outputs()[-1]["output"][0]
        value = prev_output["value"] - 3
        return [{"value": value}]
    
    def validate_configuration(self) -> List[str]:
        return []

# Create workflow
async def main():
    # Create nodes
    input_node = InputNode(initial_value=5)
    multiply_node = MultiplyNode(name="Multiply by 4")
    add_node = AddNode(name="Add 2")
    subtract_node = SubtractNode(name="Subtract 3")
    
    # Create graph and add nodes
    graph = WorkflowGraph()
    graph.add_node(input_node)
    graph.add_node(multiply_node)
    graph.add_node(add_node)
    graph.add_node(subtract_node)
    
    # Connect nodes
    graph.add_edge(input_node.node_id, multiply_node.node_id)
    graph.add_edge(multiply_node.node_id, add_node.node_id)
    graph.add_edge(add_node.node_id, subtract_node.node_id)
    
    # Print graph
    graph.print_graph_compact()
    
    # Execute workflow
    engine = WorkflowExecutionEngine()
    output = await engine.execute_workflow(graph)
    
    print(f"\nWorkflow Status: {output.status.value}")
    print(f"Duration: {output.duration:.3f}s")
    
    # Get final output
    final_token = output.output_tokens[0]
    final_output = final_token.get_all_previous_outputs()[-1]["output"][0]
    print(f"Final value: {final_output['value']}")
    print(f"Calculation: 5 * 4 + 2 - 3 = {final_output['value']}")
    #print(output.output_tokens[0].progressive_outputs)
    print(f"Execution Trace: {add_node.get_last_execution()}")

if __name__ == "__main__":
    asyncio.run(main())
