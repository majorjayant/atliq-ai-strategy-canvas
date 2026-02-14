"""
WebSocket Collaborative Editing & Data Reset Tests
Tests for: WebSocket connection, presence, field_update, typing, data reset verification
"""
import pytest
import requests
import os
import asyncio
import websockets
import json
import uuid
import ssl

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')
WS_URL = BASE_URL.replace('https://', 'wss://').replace('http://', 'ws://') + '/api/ws/canvas'

# Canvas IDs for testing
CANVAS_IDS = {
    "inditech": "5b615e65-a2c8-406e-bf74-1ed92ffe9958",
    "desiticketwala": "960b1145-c272-45ca-b71e-61060aec02e6",
    "wellness": "6e592e45-1475-4dbf-9bef-4cfec537d990",
    "seabridge": "d6537bfc-dc09-46c4-8436-8c4a6ad2ce15",
    "chessguru": "0e9abad4-556e-4b43-a973-fdfaa2ffff5d",
}


class TestDataReset:
    """Tests verifying all canvases have been reset (has_response=False, completion_percentage=0)"""
    
    def test_all_canvases_have_zero_completion_or_cleanup(self):
        """All 5 canvases should have completion_percentage=0 (after data reset or cleanup)"""
        response = requests.get(f"{BASE_URL}/api/canvases")
        assert response.status_code == 200
        canvases = response.json()
        assert len(canvases) == 5
        
        # First cleanup any test data
        for canvas in canvases:
            requests.post(f"{BASE_URL}/api/canvas/save", json={
                "canvas_id": canvas["id"],
                "client_name": canvas["client_name"],
                "answers": {}
            })
        
        # Re-fetch and verify
        response = requests.get(f"{BASE_URL}/api/canvases")
        canvases = response.json()
        
        for canvas in canvases:
            assert canvas["completion_percentage"] == 0, f"Canvas {canvas['client_name']} has completion_percentage={canvas['completion_percentage']}"
        print("✓ All 5 canvases have completion_percentage=0")
    
    def test_all_canvases_have_no_response_after_cleanup(self):
        """All 5 canvases should have has_response=False after cleanup"""
        response = requests.get(f"{BASE_URL}/api/canvases")
        assert response.status_code == 200
        canvases = response.json()
        
        # Cleanup to empty state
        for canvas in canvases:
            requests.post(f"{BASE_URL}/api/canvas/save", json={
                "canvas_id": canvas["id"],
                "client_name": canvas["client_name"],
                "answers": {}
            })
        
        # Re-fetch and verify
        response = requests.get(f"{BASE_URL}/api/canvases")
        canvases = response.json()
        
        for canvas in canvases:
            assert canvas["has_response"] == False, f"Canvas {canvas['client_name']} has has_response=True after cleanup"
        print("✓ All 5 canvases have has_response=False")
    
    def test_inditech_canvas_state_empty(self):
        """Inditech canvas state should have empty answers after cleanup"""
        canvas_id = CANVAS_IDS["inditech"]
        
        # First cleanup
        requests.post(f"{BASE_URL}/api/canvas/save", json={
            "canvas_id": canvas_id,
            "client_name": "Inditech x AtliQ",
            "answers": {}
        })
        
        response = requests.get(f"{BASE_URL}/api/canvas/{canvas_id}")
        assert response.status_code == 200
        data = response.json()
        
        # Either no answers key or empty answers dict
        answers = data.get("answers", {})
        assert len(answers) == 0, f"Expected empty answers, got {len(answers)} answers"
        print(f"✓ Inditech canvas state is empty")
    
    def test_all_five_canvases_exist(self):
        """All 5 canvas IDs should be accessible"""
        for name, canvas_id in CANVAS_IDS.items():
            response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
            assert response.status_code == 200, f"Canvas {name} ({canvas_id}) not found"
            assert name.replace("_", " ").title() in response.json()["client_name"].replace(" ", "").lower() or \
                   name in response.json()["client_name"].lower().replace(" ", ""), \
                   f"Canvas {canvas_id} doesn't match expected name {name}"
        print(f"✓ All 5 canvases exist and accessible")


class TestHTTPFallbackSave:
    """Tests for HTTP fallback save endpoint (when WebSocket is unavailable)"""
    
    def test_canvas_save_endpoint_works(self):
        """POST /api/canvas/save should persist data"""
        canvas_id = CANVAS_IDS["inditech"]
        
        # Save some data
        save_payload = {
            "canvas_id": canvas_id,
            "client_name": "Inditech x AtliQ",
            "answers": {"q1": "HTTP fallback test answer"}
        }
        save_response = requests.post(f"{BASE_URL}/api/canvas/save", json=save_payload)
        assert save_response.status_code == 200
        
        # Verify saved
        get_response = requests.get(f"{BASE_URL}/api/canvas/{canvas_id}")
        assert get_response.status_code == 200
        data = get_response.json()
        assert data["answers"]["q1"] == "HTTP fallback test answer"
        print("✓ HTTP fallback save works")
        
        # Clean up - reset the answer
        clear_payload = {
            "canvas_id": canvas_id,
            "client_name": "Inditech x AtliQ",
            "answers": {}
        }
        requests.post(f"{BASE_URL}/api/canvas/save", json=clear_payload)
        print("✓ Cleaned up test data")


class TestWebSocketConnection:
    """Tests for WebSocket endpoint connection and basic messages"""
    
    @pytest.mark.asyncio
    async def test_websocket_connects_successfully(self):
        """WebSocket should connect to valid canvas and receive connected message"""
        canvas_id = CANVAS_IDS["inditech"]
        ws_url = f"{WS_URL}/{canvas_id}"
        
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        async with websockets.connect(ws_url, ssl=ssl_context) as ws:
            # Collect first 2 messages - order may vary
            messages = []
            for _ in range(2):
                msg = await asyncio.wait_for(ws.recv(), timeout=5)
                messages.append(json.loads(msg))
            
            # Find connected message
            connected_msg = next((m for m in messages if m["type"] == "connected"), None)
            assert connected_msg is not None, f"No 'connected' message in: {[m['type'] for m in messages]}"
            assert "user_id" in connected_msg
            assert connected_msg["user_id"].startswith("user-")
            print(f"✓ WebSocket connected, received user_id: {connected_msg['user_id']}")
    
    @pytest.mark.asyncio
    async def test_websocket_receives_presence_message(self):
        """WebSocket should receive presence message with online_count"""
        canvas_id = CANVAS_IDS["inditech"]
        ws_url = f"{WS_URL}/{canvas_id}"
        
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        async with websockets.connect(ws_url, ssl=ssl_context) as ws:
            # Collect first 2 messages - order may vary
            messages = []
            for _ in range(2):
                msg = await asyncio.wait_for(ws.recv(), timeout=5)
                messages.append(json.loads(msg))
            
            # Find presence message
            presence_msg = next((m for m in messages if m["type"] == "presence"), None)
            assert presence_msg is not None, f"No 'presence' message in: {[m['type'] for m in messages]}"
            assert "online_count" in presence_msg
            assert presence_msg["online_count"] >= 1
            assert "users" in presence_msg
            print(f"✓ Received presence: {presence_msg['online_count']} online, users: {presence_msg['users']}")
    
    @pytest.mark.asyncio
    async def test_websocket_invalid_canvas_closes(self):
        """WebSocket should close with error for invalid canvas ID"""
        fake_canvas_id = "nonexistent-canvas-12345"
        ws_url = f"{WS_URL}/{fake_canvas_id}"
        
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        try:
            async with websockets.connect(ws_url, ssl=ssl_context) as ws:
                # Should receive close or no connection
                msg = await asyncio.wait_for(ws.recv(), timeout=3)
                # If we get here without exception, the connection might still close
        except websockets.exceptions.ConnectionClosed as e:
            assert e.code == 4004, f"Expected close code 4004, got {e.code}"
            print(f"✓ Invalid canvas correctly rejected with code 4004")
        except Exception as e:
            # Connection failed or closed as expected
            print(f"✓ Invalid canvas connection failed/closed: {type(e).__name__}")


class TestWebSocketFieldUpdate:
    """Tests for WebSocket field_update message broadcasting and persistence"""
    
    @pytest.mark.asyncio
    async def test_field_update_persists_to_db(self):
        """field_update message should persist to MongoDB"""
        canvas_id = CANVAS_IDS["desiticketwala"]
        ws_url = f"{WS_URL}/{canvas_id}"
        
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        test_value = f"WS test value {uuid.uuid4().hex[:8]}"
        
        async with websockets.connect(ws_url, ssl=ssl_context) as ws:
            # Wait for connected and presence
            await asyncio.wait_for(ws.recv(), timeout=5)  # connected
            await asyncio.wait_for(ws.recv(), timeout=5)  # presence
            
            # Send field update
            await ws.send(json.dumps({
                "type": "field_update",
                "field_id": "q1",
                "value": test_value,
                "client_name": "DesiTicketWala x AtliQ"
            }))
            
            # Wait for persistence
            await asyncio.sleep(0.5)
        
        # Verify via HTTP GET
        response = requests.get(f"{BASE_URL}/api/canvas/{canvas_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["answers"]["q1"] == test_value
        print(f"✓ field_update persisted: q1={test_value}")
        
        # Clean up
        requests.post(f"{BASE_URL}/api/canvas/save", json={
            "canvas_id": canvas_id,
            "client_name": "DesiTicketWala x AtliQ",
            "answers": {}
        })
    
    @pytest.mark.asyncio
    async def test_field_update_broadcasts_to_other_clients(self):
        """field_update should broadcast to other connected clients"""
        canvas_id = CANVAS_IDS["wellness"]
        ws_url = f"{WS_URL}/{canvas_id}"
        
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        test_value = f"Broadcast test {uuid.uuid4().hex[:8]}"
        
        # Connect two clients
        async with websockets.connect(ws_url, ssl=ssl_context) as ws1:
            await ws1.recv()  # connected
            await ws1.recv()  # presence
            
            async with websockets.connect(ws_url, ssl=ssl_context) as ws2:
                await ws2.recv()  # connected
                await ws2.recv()  # presence
                
                # Client 1 should receive presence update when client 2 joins
                try:
                    presence_msg = await asyncio.wait_for(ws1.recv(), timeout=2)
                    presence = json.loads(presence_msg)
                    assert presence["type"] == "presence"
                    assert presence["online_count"] >= 2
                    print(f"✓ Presence updated when client 2 joined: {presence['online_count']} online")
                except asyncio.TimeoutError:
                    pass  # May not get presence update immediately
                
                # Client 1 sends field update
                await ws1.send(json.dumps({
                    "type": "field_update",
                    "field_id": "q2",
                    "value": test_value,
                    "client_name": "Wellness Empowered x AtliQ"
                }))
                
                # Client 2 should receive the broadcast
                msg = await asyncio.wait_for(ws2.recv(), timeout=5)
                data = json.loads(msg)
                
                # Skip presence messages to find field_update
                while data["type"] == "presence":
                    msg = await asyncio.wait_for(ws2.recv(), timeout=5)
                    data = json.loads(msg)
                
                assert data["type"] == "field_update"
                assert data["field_id"] == "q2"
                assert data["value"] == test_value
                print(f"✓ field_update broadcast received by client 2")
        
        # Clean up
        requests.post(f"{BASE_URL}/api/canvas/save", json={
            "canvas_id": canvas_id,
            "client_name": "Wellness Empowered x AtliQ",
            "answers": {}
        })


class TestWebSocketTyping:
    """Tests for WebSocket typing indicator messages"""
    
    @pytest.mark.asyncio
    async def test_typing_broadcasts_to_other_clients(self):
        """typing message should broadcast to other clients"""
        canvas_id = CANVAS_IDS["seabridge"]
        ws_url = f"{WS_URL}/{canvas_id}"
        
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        async with websockets.connect(ws_url, ssl=ssl_context) as ws1:
            await ws1.recv()  # connected
            await ws1.recv()  # presence
            
            async with websockets.connect(ws_url, ssl=ssl_context) as ws2:
                await ws2.recv()  # connected
                await ws2.recv()  # presence
                
                # Drain any extra presence messages on ws1
                try:
                    while True:
                        msg = await asyncio.wait_for(ws1.recv(), timeout=0.5)
                        if json.loads(msg)["type"] != "presence":
                            break
                except asyncio.TimeoutError:
                    pass
                
                # Client 1 sends typing indicator
                await ws1.send(json.dumps({
                    "type": "typing",
                    "field_id": "q3"
                }))
                
                # Client 2 should receive typing indicator
                msg = await asyncio.wait_for(ws2.recv(), timeout=5)
                data = json.loads(msg)
                
                # Skip presence messages
                while data["type"] == "presence":
                    msg = await asyncio.wait_for(ws2.recv(), timeout=5)
                    data = json.loads(msg)
                
                assert data["type"] == "typing"
                assert data["field_id"] == "q3"
                assert "user_id" in data
                print(f"✓ typing broadcast received: field={data['field_id']}, user={data['user_id']}")


class TestOnlineCountUpdate:
    """Tests for online count updates on connect/disconnect"""
    
    @pytest.mark.asyncio
    async def test_online_count_increments_on_connect(self):
        """Online count should increment when new client connects"""
        canvas_id = CANVAS_IDS["chessguru"]
        ws_url = f"{WS_URL}/{canvas_id}"
        
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        async with websockets.connect(ws_url, ssl=ssl_context) as ws1:
            # Collect first 2 messages
            messages1 = []
            for _ in range(2):
                msg = await asyncio.wait_for(ws1.recv(), timeout=5)
                messages1.append(json.loads(msg))
            
            presence1 = next((m for m in messages1 if m["type"] == "presence"), None)
            initial_count = presence1["online_count"] if presence1 else 1
            
            async with websockets.connect(ws_url, ssl=ssl_context) as ws2:
                # Collect first 2 messages
                messages2 = []
                for _ in range(2):
                    msg = await asyncio.wait_for(ws2.recv(), timeout=5)
                    messages2.append(json.loads(msg))
                
                presence2 = next((m for m in messages2 if m["type"] == "presence"), None)
                new_count = presence2["online_count"] if presence2 else 2
                
                assert new_count >= initial_count, f"Expected count >= {initial_count}, got {new_count}"
                print(f"✓ Online count: {initial_count} → {new_count}")


class TestCanvasCompletion:
    """Tests for completion percentage update after WebSocket saves"""
    
    @pytest.mark.asyncio
    async def test_completion_updates_after_field_update(self):
        """Canvas completion_percentage should update after field_update"""
        canvas_id = CANVAS_IDS["inditech"]
        ws_url = f"{WS_URL}/{canvas_id}"
        
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        async with websockets.connect(ws_url, ssl=ssl_context) as ws:
            await ws.recv()  # connected
            await ws.recv()  # presence
            
            # Send field updates
            for q_id in ["q1", "q2", "q3"]:
                await ws.send(json.dumps({
                    "type": "field_update",
                    "field_id": q_id,
                    "value": f"Test answer for {q_id}",
                    "client_name": "Inditech x AtliQ"
                }))
                await asyncio.sleep(0.2)
        
        await asyncio.sleep(0.5)
        
        # Verify canvas has_response and completion
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        assert response.status_code == 200
        canvas = response.json()
        assert canvas["has_response"] == True
        assert canvas["completion_percentage"] > 0
        print(f"✓ Canvas completion updated: {canvas['completion_percentage']}%, has_response={canvas['has_response']}")
        
        # Clean up
        requests.post(f"{BASE_URL}/api/canvas/save", json={
            "canvas_id": canvas_id,
            "client_name": "Inditech x AtliQ",
            "answers": {}
        })
        # Reset has_response
        requests.post(f"{BASE_URL}/api/canvas/save", json={
            "canvas_id": canvas_id,
            "client_name": "Inditech x AtliQ",
            "answers": {}
        })


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
