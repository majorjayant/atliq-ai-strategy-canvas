"""
Strategy Canvas API Tests
Tests for: Canvases CRUD, Canvas State, Parse, Deploy endpoints
"""
import pytest
import requests
import os
import uuid

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')

class TestHealthAndRoot:
    """Test basic API health and root endpoint"""
    
    def test_api_root_returns_message(self):
        """Test GET /api/ returns welcome message"""
        response = requests.get(f"{BASE_URL}/api/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "Strategy Canvas Engine API" in data["message"]
        print("✓ API root endpoint working")


class TestCanvasesEndpoints:
    """Tests for /api/canvases endpoints"""
    
    def test_list_canvases(self):
        """Test GET /api/canvases returns list of canvases"""
        response = requests.get(f"{BASE_URL}/api/canvases")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ List canvases: Found {len(data)} canvases")
        
    def test_get_specific_canvas_exists(self):
        """Test GET /api/canvases/:id returns canvas data"""
        canvas_id = "5b615e65-a2c8-406e-bf74-1ed92ffe9958"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == canvas_id
        assert "client_name" in data
        assert "config" in data
        assert "section_count" in data
        assert "question_count" in data
        print(f"✓ Get canvas: {data['client_name']} with {data['question_count']} questions")
        
    def test_get_nonexistent_canvas_returns_404(self):
        """Test GET /api/canvases/:id returns 404 for nonexistent"""
        fake_id = "nonexistent-canvas-id-12345"
        response = requests.get(f"{BASE_URL}/api/canvases/{fake_id}")
        assert response.status_code == 404
        print("✓ Nonexistent canvas returns 404")
        
    def test_create_canvas_and_verify(self):
        """Test POST /api/canvases creates new canvas"""
        test_config = {
            "clientName": "TEST_Canvas_Creation",
            "sections": [
                {
                    "id": "section-1",
                    "title": "Test Section",
                    "description": "Test Description",
                    "phase": 1,
                    "color": "blue",
                    "questions": [
                        {
                            "id": "q1",
                            "label": "Test Question",
                            "description": "A test question",
                            "icon": "HelpCircle",
                            "componentType": "textarea",
                            "placeholder": "Enter your answer",
                            "reasoning": "For testing",
                            "minHeight": 100,
                            "required": True
                        }
                    ]
                }
            ]
        }
        
        create_payload = {
            "client_name": "TEST_Canvas_Creation",
            "config": test_config
        }
        
        response = requests.post(f"{BASE_URL}/api/canvases", json=create_payload)
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert data["client_name"] == "TEST_Canvas_Creation"
        assert data["section_count"] == 1
        assert data["question_count"] == 1
        
        canvas_id = data["id"]
        print(f"✓ Created canvas: {canvas_id}")
        
        # Verify via GET
        get_response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        assert get_response.status_code == 200
        get_data = get_response.json()
        assert get_data["id"] == canvas_id
        assert get_data["client_name"] == "TEST_Canvas_Creation"
        print("✓ Verified canvas creation via GET")
        
        # Cleanup - delete
        delete_response = requests.delete(f"{BASE_URL}/api/canvases/{canvas_id}")
        assert delete_response.status_code == 200
        print("✓ Cleaned up test canvas")
        
        # Verify deletion
        verify_response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        assert verify_response.status_code == 404
        print("✓ Verified canvas deletion (404)")


class TestCanvasStateEndpoints:
    """Tests for canvas state/responses endpoints"""
    
    def test_get_canvas_state(self):
        """Test GET /api/canvas/:id returns saved answers"""
        canvas_id = "5b615e65-a2c8-406e-bf74-1ed92ffe9958"
        response = requests.get(f"{BASE_URL}/api/canvas/{canvas_id}")
        assert response.status_code == 200
        data = response.json()
        assert "canvas_id" in data
        assert "answers" in data
        print(f"✓ Get canvas state: {len(data.get('answers', {}))} answers saved")
    
    def test_get_canvas_state_nonexistent_returns_empty(self):
        """Test GET /api/canvas/:id returns empty for nonexistent canvas"""
        fake_id = "nonexistent-canvas-12345"
        response = requests.get(f"{BASE_URL}/api/canvas/{fake_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["canvas_id"] == fake_id
        assert data["answers"] == {}
        print("✓ Nonexistent canvas state returns empty answers")
        
    def test_save_canvas_state(self):
        """Test POST /api/canvas/save saves answers"""
        # First create a test canvas
        test_config = {
            "clientName": "TEST_State_Canvas",
            "sections": [
                {
                    "id": "section-1",
                    "title": "Test Section",
                    "description": "Test",
                    "phase": 1,
                    "color": "blue",
                    "questions": [
                        {"id": "q1", "label": "Q1", "description": "Desc", "icon": "HelpCircle", "componentType": "textarea", "placeholder": "", "reasoning": "", "minHeight": 100, "required": True}
                    ]
                }
            ]
        }
        create_response = requests.post(f"{BASE_URL}/api/canvases", json={"client_name": "TEST_State_Canvas", "config": test_config})
        assert create_response.status_code == 200
        canvas_id = create_response.json()["id"]
        
        try:
            # Save state
            save_payload = {
                "canvas_id": canvas_id,
                "client_name": "TEST_State_Canvas",
                "answers": {"q1": "Test answer for question 1"}
            }
            save_response = requests.post(f"{BASE_URL}/api/canvas/save", json=save_payload)
            assert save_response.status_code == 200
            data = save_response.json()
            assert data["canvas_id"] == canvas_id
            assert data["answers"]["q1"] == "Test answer for question 1"
            print("✓ Saved canvas state")
            
            # Verify state was saved
            get_response = requests.get(f"{BASE_URL}/api/canvas/{canvas_id}")
            assert get_response.status_code == 200
            get_data = get_response.json()
            assert get_data["answers"]["q1"] == "Test answer for question 1"
            print("✓ Verified state persistence via GET")
            
            # Verify canvas has_response updated
            canvas_response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
            assert canvas_response.status_code == 200
            assert canvas_response.json()["has_response"] == True
            print("✓ Verified canvas has_response flag updated")
            
        finally:
            # Cleanup
            requests.delete(f"{BASE_URL}/api/canvases/{canvas_id}")
            print("✓ Cleaned up test state canvas")


class TestCanvasResponses:
    """Tests for canvas responses endpoint"""
    
    def test_get_canvas_responses(self):
        """Test GET /api/canvases/:id/responses"""
        canvas_id = "5b615e65-a2c8-406e-bf74-1ed92ffe9958"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}/responses")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ Get canvas responses: {len(data)} response(s) found")


class TestOnlineStatus:
    """Tests for online/offline status endpoints"""
    
    def test_mark_canvas_online(self):
        """Test POST /api/canvases/:id/online"""
        canvas_id = "5b615e65-a2c8-406e-bf74-1ed92ffe9958"
        response = requests.post(f"{BASE_URL}/api/canvases/{canvas_id}/online")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        print("✓ Mark canvas online")
        
    def test_mark_canvas_offline(self):
        """Test POST /api/canvases/:id/offline"""
        canvas_id = "5b615e65-a2c8-406e-bf74-1ed92ffe9958"
        response = requests.post(f"{BASE_URL}/api/canvases/{canvas_id}/offline")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        print("✓ Mark canvas offline")


class TestParseAndDeploy:
    """Tests for parse and deploy endpoints"""
    
    def test_parse_questionnaire(self):
        """Test POST /api/parse parses raw text"""
        sample_text = """Phase 1: Test Phase
Context: Testing the parser.

1. Test Question: What is your answer?

Reasoning: For testing purposes.

2. Multi Choice: Pick one

Options:
- Option A
- Option B
- Option C

Reasoning: Testing options parsing.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": sample_text,
            "client_name": "TEST_Parser_Canvas"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "config" in data
        assert data["config"]["clientName"] == "TEST_Parser_Canvas"
        assert "sections" in data["config"]
        assert len(data["config"]["sections"]) > 0
        print(f"✓ Parse questionnaire: {len(data['config']['sections'])} sections created")
    
    def test_deploy_canvas(self):
        """Test POST /api/canvas/deploy deploys a config"""
        test_config = {
            "clientName": "TEST_Deployed_Canvas",
            "sections": [
                {
                    "id": "section-1",
                    "title": "Deployed Section",
                    "description": "Test deployed",
                    "phase": 1,
                    "color": "purple",
                    "questions": [
                        {"id": "q1", "label": "Deploy Q", "description": "Testing deploy", "icon": "Zap", "componentType": "textarea", "placeholder": "", "reasoning": "", "minHeight": 100, "required": True}
                    ]
                }
            ]
        }
        
        response = requests.post(f"{BASE_URL}/api/canvas/deploy", json=test_config)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "canvas_id" in data
        
        canvas_id = data["canvas_id"]
        print(f"✓ Deploy canvas: {canvas_id}")
        
        # Verify deployment
        verify_response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        assert verify_response.status_code == 200
        verify_data = verify_response.json()
        assert verify_data["client_name"] == "TEST_Deployed_Canvas"
        print("✓ Verified deployed canvas exists")
        
        # Cleanup
        requests.delete(f"{BASE_URL}/api/canvases/{canvas_id}")
        print("✓ Cleaned up deployed canvas")


class TestStatusEndpoints:
    """Tests for status check endpoints (legacy)"""
    
    def test_create_status_check(self):
        """Test POST /api/status creates a status check"""
        response = requests.post(f"{BASE_URL}/api/status", json={
            "client_name": "TEST_Status_Check"
        })
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert data["client_name"] == "TEST_Status_Check"
        print("✓ Create status check")
    
    def test_get_status_checks(self):
        """Test GET /api/status returns list"""
        response = requests.get(f"{BASE_URL}/api/status")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        print(f"✓ Get status checks: {len(data)} found")


class TestParserSelfLearning:
    """Tests for parser self-learning endpoints"""
    
    def test_get_parser_rules(self):
        """Test GET /api/parser/rules returns learned rules"""
        response = requests.get(f"{BASE_URL}/api/parser/rules")
        assert response.status_code == 200
        data = response.json()
        assert "type" in data
        assert data["type"] == "learned"
        assert "component_overrides" in data
        assert "icon_overrides" in data
        print("✓ Get parser rules endpoint working")
    
    def test_submit_parser_feedback(self):
        """Test POST /api/parser/feedback accepts corrections"""
        feedback = {
            "canvas_id": "test-feedback-canvas",
            "corrections": [
                {
                    "question_id": "q5",
                    "field": "componentType",
                    "old": "radio-card",
                    "new": "textarea",
                    "label": "monetization strategy"
                }
            ]
        }
        response = requests.post(f"{BASE_URL}/api/parser/feedback", json=feedback)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "learned_rules" in data
        print("✓ Parser feedback endpoint working")
    
    def test_parser_assigns_textarea_for_no_options(self):
        """Test parser assigns textarea when no options present"""
        sample_text = """Phase 1: Test Phase
Context: Testing parser behavior.

1. Open Question: What is your strategy?

Reasoning: This is an open-ended question with no options.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": sample_text,
            "client_name": "TEST_Parser_NoOptions"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        
        questions = data["config"]["sections"][0]["questions"]
        assert len(questions) == 1
        assert questions[0]["componentType"] == "textarea"
        assert "options" not in questions[0] or len(questions[0].get("options", [])) == 0
        print("✓ Parser assigns textarea for questions without options")
    
    def test_parser_assigns_radio_for_options(self):
        """Test parser assigns radio-card when options are present"""
        sample_text = """Phase 1: Test Phase
Context: Testing parser behavior.

1. Choice Question: Which option do you prefer?

Options:
- Option A
- Option B
- Option C

Reasoning: This has explicit options.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": sample_text,
            "client_name": "TEST_Parser_WithOptions"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        
        questions = data["config"]["sections"][0]["questions"]
        assert len(questions) == 1
        assert questions[0]["componentType"] == "radio-card"
        assert "options" in questions[0]
        assert len(questions[0]["options"]) == 3
        print("✓ Parser assigns radio-card for questions with options")


class TestExistingCanvasData:
    """Tests specific to the existing canvas data"""
    
    def test_existing_canvas_has_correct_structure(self):
        """Test the existing Inditech canvas has correct structure"""
        canvas_id = "5b615e65-a2c8-406e-bf74-1ed92ffe9958"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        assert response.status_code == 200
        data = response.json()
        
        # Verify client name
        assert "Inditech" in data["client_name"]
        assert "AtliQ" in data["client_name"]
        
        # Verify stats
        assert data["section_count"] == 5
        assert data["question_count"] == 20
        
        # Verify config structure
        config = data["config"]
        assert config["clientName"] == "Inditech x AtliQ"
        assert len(config["sections"]) == 5
        
        # Verify sections have correct colors
        colors = [s["color"] for s in config["sections"]]
        assert "blue" in colors
        assert "purple" in colors
        assert "green" in colors
        assert "amber" in colors
        
        print("✓ Existing canvas has correct structure and data")
    
    def test_existing_canvas_has_responses(self):
        """Test the existing canvas has saved responses"""
        canvas_id = "5b615e65-a2c8-406e-bf74-1ed92ffe9958"
        response = requests.get(f"{BASE_URL}/api/canvas/{canvas_id}")
        assert response.status_code == 200
        data = response.json()
        
        # Should have answers
        assert "answers" in data
        answers = data["answers"]
        assert len(answers) > 0
        
        # Verify at least some questions have answers
        assert "q1" in answers or "q3" in answers or "q4" in answers
        print(f"✓ Existing canvas has {len(answers)} saved answers")
    
    def test_existing_canvas_questions_have_correct_component_types(self):
        """Test all 20 questions have appropriate componentType based on options"""
        canvas_id = "5b615e65-a2c8-406e-bf74-1ed92ffe9958"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        assert response.status_code == 200
        data = response.json()
        
        questions = []
        for section in data["config"]["sections"]:
            questions.extend(section["questions"])
        
        assert len(questions) == 20, f"Expected 20 questions, got {len(questions)}"
        
        textarea_count = 0
        radio_count = 0
        
        for q in questions:
            comp_type = q.get("componentType")
            has_options = q.get("options") and len(q["options"]) > 0
            
            if has_options:
                # Questions with options should have radio-card or multi-select
                assert comp_type in ["radio-card", "multi-select"], \
                    f"Question {q['id']} has options but componentType is {comp_type}"
                radio_count += 1
            else:
                # Questions without options should be textarea
                assert comp_type == "textarea", \
                    f"Question {q['id']} has no options but componentType is {comp_type}"
                textarea_count += 1
        
        print(f"✓ All 20 questions have correct componentType: {textarea_count} textarea, {radio_count} radio-card")
        
        # Specific check for Q10 which should have options
        q10 = next((q for q in questions if q["id"] == "q10"), None)
        assert q10 is not None, "Q10 not found"
        assert q10["componentType"] == "radio-card", f"Q10 should be radio-card, got {q10['componentType']}"
        assert "options" in q10 and len(q10["options"]) > 0, "Q10 should have options"
        print("✓ Q10 (Truth Protocol) correctly has radio-card with options")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
