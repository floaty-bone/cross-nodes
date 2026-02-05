"""
Integration tests for workflow management endpoints.

Tests CRUD operations for workflows, nodes, and edges with cycle detection.

Run the FastAPI server first, then execute: pytest backend/tests/integration/test_workflow_endpoints.py
"""

import requests
import json
from typing import Dict, Optional

BASE_URL = "http://localhost:8000"


def print_response(title: str, response: requests.Response):
    """Pretty print API responses."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")
    print(f"Status: {response.status_code}")
    try:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except:
        print(f"Response: {response.text}")


def setup_test_user() -> Optional[Dict[str, str]]:
    """Create and login test user, return auth headers."""
    print("\n📋 SETUP: Creating Test User")
    
    # Register test user
    user_data = {
        "email": "ali.abouelazzsn10@gmail.com",
        "username": "ali",
        "password": "helloworld56"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
    print_response("Register Test User", response)
    
    # Login (even if user already exists)
    login_data = {
        "username": user_data["email"],
        "password": user_data["password"]
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
    print_response("Login Test User", response)
    
    if response.status_code != 200:
        print("❌ Login failed. Check credentials or verify email.")
        return None
    
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_workflow_complete_lifecycle():
    """Test complete workflow CRUD operations."""
    
    print("\n" + "="*60)
    print("  🔄 WORKFLOW CRUD TEST SUITE")
    print("="*60)
    
    # Setup
    headers = setup_test_user()
    if not headers:
        return
    
    workflow_id = None
    node1_id = None
    node2_id = None
    node3_id = None
    edge1_id = None
    
    # ============================================
    # TEST 1: Create Workflow
    # ============================================
    
    print("\n🔹 TEST 1: Create Workflow")
    workflow_data = {
        "name": "Test Mathematical Workflow",
        "description": "A workflow to test mathematical operations"
    }
    
    response = requests.post(
        f"{BASE_URL}/workflows/",
        json=workflow_data,
        headers=headers
    )
    print_response("Create Workflow", response)
    assert response.status_code == 201, "Should create workflow"
    
    workflow_id = response.json()["id"]
    print(f"✅ Created workflow ID: {workflow_id}")
    
    # ============================================
    # TEST 2: List Workflows
    # ============================================
    
    print("\n🔹 TEST 2: List Workflows")
    response = requests.get(f"{BASE_URL}/workflows/", headers=headers)
    print_response("List Workflows", response)
    assert response.status_code == 200, "Should list workflows"
    
    workflows = response.json()
    assert workflows["total"] >= 1, "Should have at least one workflow"
    print(f"✅ Found {workflows['total']} workflow(s)")
    
    # ============================================
    # TEST 3: Get Workflow by ID
    # ============================================
    
    print("\n🔹 TEST 3: Get Workflow by ID")
    response = requests.get(
        f"{BASE_URL}/workflows/{workflow_id}",
        headers=headers
    )
    print_response("Get Workflow", response)
    assert response.status_code == 200, "Should get workflow"
    assert response.json()["name"] == workflow_data["name"]
    print("✅ Retrieved workflow successfully")
    
    # ============================================
    # TEST 4: Update Workflow
    # ============================================
    
    print("\n🔹 TEST 4: Update Workflow")
    update_data = {
        "name": "Updated Mathematical Workflow",
        "description": "Updated description"
    }
    
    response = requests.patch(
        f"{BASE_URL}/workflows/{workflow_id}",
        json=update_data,
        headers=headers
    )
    print_response("Update Workflow", response)
    assert response.status_code == 200, "Should update workflow"
    assert response.json()["name"] == update_data["name"]
    print("✅ Updated workflow successfully")
    
    # ============================================
    # TEST 5: Get Available Node Types
    # ============================================
    
    print("\n🔹 TEST 5: Get Available Node Types")
    response = requests.get(
        f"{BASE_URL}/workflows/node-types/available",
        headers=headers
    )
    print_response("Available Node Types", response)
    assert response.status_code == 200, "Should get node types"
    
    node_types = response.json()["node_types"]
    print(f"✅ Found {len(node_types)} registered node types")
    
    # Verify expected node types exist
    expected_types = ["InputNode", "MultiplyNode", "AddNode", "SubtractNode"]
    for node_type in expected_types:
        assert node_type in node_types, f"Node type {node_type} should be registered"
    
    # ============================================
    # TEST 6: Create Nodes
    # ============================================
    
    print("\n🔹 TEST 6: Create Nodes")
    
    # Node 1: Input Node
    node1_data = {
        "workflow_id": workflow_id,
        "node_type": "InputNode",
        "name": "Input: 5",
        "config": {"initial_value": 5},
        "position": {"x": 100, "y": 100}
    }
    
    response = requests.post(
        f"{BASE_URL}/workflows/{workflow_id}/nodes",
        json=node1_data,
        headers=headers
    )
    print_response("Create Input Node", response)
    assert response.status_code == 201, "Should create input node"
    node1_id = response.json()["id"]
    print(f"✅ Created input node ID: {node1_id}")
    
    # Node 2: Multiply Node
    node2_data = {
        "workflow_id": workflow_id,
        "node_type": "MultiplyNode",
        "name": "Multiply by 4",
        "config": {},
        "position": {"x": 300, "y": 100}
    }
    
    response = requests.post(
        f"{BASE_URL}/workflows/{workflow_id}/nodes",
        json=node2_data,
        headers=headers
    )
    print_response("Create Multiply Node", response)
    assert response.status_code == 201, "Should create multiply node"
    node2_id = response.json()["id"]
    print(f"✅ Created multiply node ID: {node2_id}")
    
    # Node 3: Add Node
    node3_data = {
        "workflow_id": workflow_id,
        "node_type": "AddNode",
        "name": "Add 2",
        "config": {},
        "position": {"x": 500, "y": 100}
    }
    
    response = requests.post(
        f"{BASE_URL}/workflows/{workflow_id}/nodes",
        json=node3_data,
        headers=headers
    )
    print_response("Create Add Node", response)
    assert response.status_code == 201, "Should create add node"
    node3_id = response.json()["id"]
    print(f"✅ Created add node ID: {node3_id}")
    
    # ============================================
    # TEST 7: List Nodes
    # ============================================
    
    print("\n🔹 TEST 7: List Nodes")
    response = requests.get(
        f"{BASE_URL}/workflows/{workflow_id}/nodes",
        headers=headers
    )
    print_response("List Nodes", response)
    assert response.status_code == 200, "Should list nodes"
    assert response.json()["total"] == 3, "Should have 3 nodes"
    print("✅ Listed all nodes successfully")
    
    # ============================================
    # TEST 8: Get Node by ID
    # ============================================
    
    print("\n🔹 TEST 8: Get Node by ID")
    response = requests.get(
        f"{BASE_URL}/workflows/{workflow_id}/nodes/{node1_id}",
        headers=headers
    )
    print_response("Get Node", response)
    assert response.status_code == 200, "Should get node"
    assert response.json()["name"] == "Input: 5"
    print("✅ Retrieved node successfully")
    
    # ============================================
    # TEST 9: Update Node
    # ============================================
    
    print("\n🔹 TEST 9: Update Node")
    node_update = {
        "name": "Input: 10 (Updated)",
        "config": {"initial_value": 10}
    }
    
    response = requests.patch(
        f"{BASE_URL}/workflows/{workflow_id}/nodes/{node1_id}",
        json=node_update,
        headers=headers
    )
    print_response("Update Node", response)
    assert response.status_code == 200, "Should update node"
    assert response.json()["name"] == node_update["name"]
    print("✅ Updated node successfully")
    
    # ============================================
    # TEST 10: Create Edges (Valid DAG)
    # ============================================
    
    print("\n🔹 TEST 10: Create Edges (Valid DAG)")
    
    # Edge 1: Input -> Multiply
    edge1_data = {
        "workflow_id": workflow_id,
        "source_node_id": node1_id,
        "target_node_id": node2_id
    }
    
    response = requests.post(
        f"{BASE_URL}/workflows/{workflow_id}/edges",
        json=edge1_data,
        headers=headers
    )
    print_response("Create Edge 1 (Input -> Multiply)", response)
    assert response.status_code == 201, "Should create edge"
    edge1_id = response.json()["id"]
    print(f"✅ Created edge ID: {edge1_id}")
    
    # Edge 2: Multiply -> Add
    edge2_data = {
        "workflow_id": workflow_id,
        "source_node_id": node2_id,
        "target_node_id": node3_id
    }
    
    response = requests.post(
        f"{BASE_URL}/workflows/{workflow_id}/edges",
        json=edge2_data,
        headers=headers
    )
    print_response("Create Edge 2 (Multiply -> Add)", response)
    assert response.status_code == 201, "Should create edge"
    print("✅ Created valid DAG structure")
    
    # ============================================
    # TEST 11: Prevent Cycle Creation
    # ============================================
    
    print("\n🔹 TEST 11: Prevent Cycle Creation")
    
    # Try to create edge: Add -> Input (would create cycle)
    cycle_edge_data = {
        "workflow_id": workflow_id,
        "source_node_id": node3_id,
        "target_node_id": node1_id
    }
    
    response = requests.post(
        f"{BASE_URL}/workflows/{workflow_id}/edges",
        json=cycle_edge_data,
        headers=headers
    )
    print_response("Attempt to Create Cycle", response)
    assert response.status_code == 400, "Should reject cycle creation"
    assert "cycle" in response.json()["detail"].lower(), "Error should mention cycle"
    print("✅ Cycle prevention working correctly")
    
    # ============================================
    # TEST 12: Prevent Self-Loop
    # ============================================
    
    print("\n🔹 TEST 12: Prevent Self-Loop")
    
    self_loop_data = {
        "workflow_id": workflow_id,
        "source_node_id": node2_id,
        "target_node_id": node2_id
    }
    
    response = requests.post(
        f"{BASE_URL}/workflows/{workflow_id}/edges",
        json=self_loop_data,
        headers=headers
    )
    print_response("Attempt to Create Self-Loop", response)
    assert response.status_code == 422, "Should reject self-loop"
    print("✅ Self-loop prevention working correctly")
    
    # ============================================
    # TEST 13: List Edges
    # ============================================
    
    print("\n🔹 TEST 13: List Edges")
    response = requests.get(
        f"{BASE_URL}/workflows/{workflow_id}/edges",
        headers=headers
    )
    print_response("List Edges", response)
    assert response.status_code == 200, "Should list edges"
    assert response.json()["total"] == 2, "Should have 2 edges"
    print("✅ Listed all edges successfully")
    
    # ============================================
    # TEST 14: Get Edge by ID
    # ============================================
    
    print("\n🔹 TEST 14: Get Edge by ID")
    response = requests.get(
        f"{BASE_URL}/workflows/{workflow_id}/edges/{edge1_id}",
        headers=headers
    )
    print_response("Get Edge", response)
    assert response.status_code == 200, "Should get edge"
    print("✅ Retrieved edge successfully")
    
    # ============================================
    # TEST 15: Get Workflow with Full Graph
    # ============================================
    
    print("\n🔹 TEST 15: Get Workflow with Full Graph")
    response = requests.get(
        f"{BASE_URL}/workflows/{workflow_id}/graph",
        headers=headers
    )
    print_response("Get Workflow Graph", response)
    assert response.status_code == 200, "Should get workflow graph"
    
    graph = response.json()
    assert len(graph["nodes"]) == 3, "Should have 3 nodes"
    assert len(graph["edges"]) == 2, "Should have 2 edges"
    print("✅ Retrieved complete workflow graph")
    
    # ============================================
    # TEST 16: Validate Workflow Graph
    # ============================================
    
    print("\n🔹 TEST 16: Validate Workflow Graph")
    response = requests.get(
        f"{BASE_URL}/workflows/{workflow_id}/validate",
        headers=headers
    )
    print_response("Validate Graph", response)
    assert response.status_code == 200, "Should validate graph"
    
    validation = response.json()
    assert validation["is_valid"] == True, "Graph should be valid"
    assert len(validation["errors"]) == 0, "Should have no errors"
    print("✅ Graph validation passed")
    
    # ============================================
    # TEST 17: Invalid Node Type
    # ============================================
    
    print("\n🔹 TEST 17: Invalid Node Type")
    invalid_node_data = {
        "workflow_id": workflow_id,
        "node_type": "NonExistentNode",
        "name": "Invalid Node",
        "config": {},
        "position": {"x": 700, "y": 100}
    }
    
    response = requests.post(
        f"{BASE_URL}/workflows/{workflow_id}/nodes",
        json=invalid_node_data,
        headers=headers
    )
    print_response("Create Invalid Node Type", response)
    assert response.status_code == 400, "Should reject invalid node type"
    assert "invalid" in response.json()["detail"].lower()
    print("✅ Node type validation working")
    
    # ============================================
    # TEST 18: Clone Workflow
    # ============================================
    
    print("\n🔹 TEST 18: Clone Workflow")
    response = requests.post(
        f"{BASE_URL}/workflows/{workflow_id}/clone?new_name=Cloned Workflow",
        headers=headers
    )
    print_response("Clone Workflow", response)
    assert response.status_code == 201, "Should clone workflow"
    
    cloned = response.json()
    assert cloned["name"] == "Cloned Workflow"
    assert len(cloned["nodes"]) == 3, "Cloned workflow should have same nodes"
    assert len(cloned["edges"]) == 2, "Cloned workflow should have same edges"
    
    cloned_workflow_id = cloned["id"]
    print(f"✅ Cloned workflow ID: {cloned_workflow_id}")
    
    # ============================================
    # TEST 19: Bulk Create Nodes
    # ============================================
    
    print("\n🔹 TEST 19: Bulk Create Nodes")
    bulk_nodes_data = {
        "nodes": [
            {
                "workflow_id": workflow_id,
                "node_type": "SubtractNode",
                "name": "Subtract 3",
                "config": {},
                "position": {"x": 700, "y": 100}
            },
            {
                "workflow_id": workflow_id,
                "node_type": "MultiplyNode",
                "name": "Multiply by 2",
                "config": {},
                "position": {"x": 900, "y": 100}
            }
        ]
    }
    
    response = requests.post(
        f"{BASE_URL}/workflows/{workflow_id}/nodes/bulk",
        json=bulk_nodes_data,
        headers=headers
    )
    print_response("Bulk Create Nodes", response)
    assert response.status_code == 201, "Should create nodes in bulk"
    assert response.json()["total"] == 2, "Should create 2 nodes"
    print("✅ Bulk node creation successful")
    
    # ============================================
    # TEST 20: Bulk Create Edges
    # ============================================
    
    print("\n🔹 TEST 20: Bulk Create Edges")
    
    # Get the newly created nodes for bulk edges
    response = requests.get(
        f"{BASE_URL}/workflows/{workflow_id}/nodes",
        headers=headers
    )
    all_nodes = response.json()["nodes"]
    subtract_node = next(n for n in all_nodes if n["name"] == "Subtract 3")
    multiply2_node = next(n for n in all_nodes if n["name"] == "Multiply by 2")
    
    bulk_edges_data = {
        "edges": [
            {
                "workflow_id": workflow_id,
                "source_node_id": node3_id,  # Add node
                "target_node_id": subtract_node["id"]
            },
            {
                "workflow_id": workflow_id,
                "source_node_id": subtract_node["id"],
                "target_node_id": multiply2_node["id"]
            }
        ]
    }
    
    response = requests.post(
        f"{BASE_URL}/workflows/{workflow_id}/edges/bulk",
        json=bulk_edges_data,
        headers=headers
    )
    print_response("Bulk Create Edges", response)
    assert response.status_code == 201, "Should create edges in bulk"
    assert response.json()["total"] == 2, "Should create 2 edges"
    print("✅ Bulk edge creation successful")
    
    # ============================================
    # TEST 21: Delete Edge
    # ============================================
    
    print("\n🔹 TEST 21: Delete Edge")
    response = requests.delete(
        f"{BASE_URL}/workflows/{workflow_id}/edges/{edge1_id}",
        headers=headers
    )
    print_response("Delete Edge", response)
    assert response.status_code == 200, "Should delete edge"
    print("✅ Deleted edge successfully")
    
    # ============================================
    # TEST 22: Delete Node
    # ============================================
    
    print("\n🔹 TEST 22: Delete Node")
    response = requests.delete(
        f"{BASE_URL}/workflows/{workflow_id}/nodes/{node1_id}",
        headers=headers
    )
    print_response("Delete Node", response)
    assert response.status_code == 200, "Should delete node"
    print("✅ Deleted node successfully")
    
    # ============================================
    # TEST 23: Pagination
    # ============================================
    
    print("\n🔹 TEST 23: Pagination")
    response = requests.get(
        f"{BASE_URL}/workflows/?page=1&page_size=2",
        headers=headers
    )
    print_response("Paginated Workflows", response)
    assert response.status_code == 200, "Should paginate workflows"
    data = response.json()
    assert len(data["workflows"]) <= 2, "Should respect page_size"
    print(f"✅ Pagination working (page {data['page']}, showing {len(data['workflows'])} workflows)")
    
    # ============================================
    # TEST 24: Unauthorized Access
    # ============================================
    
    print("\n🔹 TEST 24: Unauthorized Access")
    response = requests.get(f"{BASE_URL}/workflows/")
    print_response("Access Without Token", response)
    assert response.status_code == 401, "Should require authentication"
    print("✅ Authentication protection working")
    
    # ============================================
    # TEST 25: Cross-User Access Prevention
    # ============================================
    
    print("\n🔹 TEST 25: Cross-User Access Prevention")
    
    # Create another user
    other_user_data = {
        "email": "other_workflow_user@test.com",
        "username": "otherworkflowuser",
        "password": "OtherPass123!6"
    }
    
    requests.post(f"{BASE_URL}/auth/register", json=other_user_data)
    
    # Login as other user
    response = requests.post(
        f"{BASE_URL}/auth/login",
        data={
            "username": other_user_data["email"],
            "password": other_user_data["password"]
        }
    )
    
    if response.status_code == 200:
        other_headers = {"Authorization": f"Bearer {response.json()['access_token']}"}
        
        # Try to access first user's workflow
        response = requests.get(
            f"{BASE_URL}/workflows/{workflow_id}",
            headers=other_headers
        )
        print_response("Other User Tries to Access Workflow", response)
        assert response.status_code == 404, "Should not access other user's workflow"
        print("✅ Cross-user access prevention working")
    
    # ============================================
    # CLEANUP: Delete Workflows
    # ============================================
    
    print("\n🧹 CLEANUP: Deleting Test Workflows")
    
    # Delete original workflow
    response = requests.delete(
        f"{BASE_URL}/workflows/{workflow_id}",
        headers=headers
    )
    print_response("Delete Original Workflow", response)
    assert response.status_code == 200, "Should delete workflow"
    
    # Delete cloned workflow
    response = requests.delete(
        f"{BASE_URL}/workflows/{cloned_workflow_id}",
        headers=headers
    )
    print_response("Delete Cloned Workflow", response)
    
    print("\n" + "="*60)
    print("  ✅ WORKFLOW CRUD TESTS COMPLETE!")
    print("="*60)


def test_workflow_import_export():
    """Test workflow import/export functionality."""
    
    print("\n" + "="*60)
    print("  📦 WORKFLOW IMPORT/EXPORT TEST")
    print("="*60)
    
    headers = setup_test_user()
    if not headers:
        return
    
    # ============================================
    # TEST: Import Complete Workflow Graph
    # ============================================
    
    print("\n🔹 TEST: Import Complete Workflow Graph")
    
    import_data = {
        "workflow_name": "Imported Mathematical Pipeline",
        "workflow_description": "Complete workflow imported from JSON",
        "nodes": [
            {
                "workflow_id": "00000000-0000-0000-0000-000000000000",  # Will be replaced
                "node_type": "InputNode",
                "name": "Input: 10",
                "config": {"initial_value": 10},
                "position": {"x": 100, "y": 100}
            },
            {
                "workflow_id": "00000000-0000-0000-0000-000000000000",
                "node_type": "MultiplyNode",
                "name": "Multiply by 3",
                "config": {},
                "position": {"x": 300, "y": 100}
            },
            {
                "workflow_id": "00000000-0000-0000-0000-000000000000",
                "node_type": "AddNode",
                "name": "Add 5",
                "config": {},
                "position": {"x": 500, "y": 100}
            }
        ],
        "edges": []  # Note: edges need actual node IDs, so import might need two-step process
    }
    
    response = requests.post(
        f"{BASE_URL}/workflows/import",
        json=import_data,
        headers=headers
    )
    print_response("Import Workflow", response)
    
    if response.status_code == 201:
        imported = response.json()
        assert imported["name"] == import_data["workflow_name"]
        assert len(imported["nodes"]) == 3
        print(f"✅ Imported workflow ID: {imported['id']}")
        
        # Cleanup
        requests.delete(
            f"{BASE_URL}/workflows/{imported['id']}",
            headers=headers
        )
    
    print("\n" + "="*60)
    print("  ✅ IMPORT/EXPORT TESTS COMPLETE!")
    print("="*60)


if __name__ == "__main__":
    try:
        # Check server connectivity
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            print("❌ Server not responding. Start with: invoke backend")
            exit(1)
        
        print("✅ Server is running\n")
        
        # Run tests
        test_workflow_complete_lifecycle()
        test_workflow_import_export()
        
        print("\n" + "="*80)
        print("  🎉 ALL WORKFLOW INTEGRATION TESTS PASSED!")
        print("="*80)
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Start with: invoke backend")
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()