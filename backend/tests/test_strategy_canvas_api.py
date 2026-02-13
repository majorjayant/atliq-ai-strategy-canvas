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


class TestDesiTicketWalaCanvas:
    """Tests for DesiTicketWala canvas with v4 parser component types"""
    
    def test_desitw_canvas_exists_with_correct_structure(self):
        """Test DesiTicketWala canvas has correct structure"""
        canvas_id = "960b1145-c272-45ca-b71e-61060aec02e6"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        assert response.status_code == 200
        data = response.json()
        
        assert data["id"] == canvas_id
        assert "DesiTicketWala" in data["client_name"]
        assert data["section_count"] == 2
        assert data["question_count"] == 10
        print(f"✓ DesiTicketWala canvas found: {data['client_name']}")
    
    def test_desitw_canvas_has_all_component_types(self):
        """Test DesiTicketWala canvas has all 6+ component types"""
        canvas_id = "960b1145-c272-45ca-b71e-61060aec02e6"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        assert response.status_code == 200
        data = response.json()
        
        questions = []
        for section in data["config"]["sections"]:
            questions.extend(section["questions"])
        
        component_types = {q["componentType"] for q in questions}
        
        # Check required component types
        assert "textarea" in component_types, "Missing textarea"
        assert "slider" in component_types, "Missing slider"
        assert "radio-card" in component_types, "Missing radio-card"
        assert "tagify" in component_types, "Missing tagify"
        assert "dropdown" in component_types, "Missing dropdown"
        assert "date-range" in component_types, "Missing date-range"
        
        print(f"✓ DesiTicketWala canvas has all component types: {component_types}")
    
    def test_desitw_q1_textarea(self):
        """Test Q1 (Market Saturation) renders as textarea"""
        canvas_id = "960b1145-c272-45ca-b71e-61060aec02e6"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q1 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q1")
        assert q1["componentType"] == "textarea"
        assert "Market Saturation" in q1["label"]
        print("✓ Q1 Market Saturation is textarea")
    
    def test_desitw_q2_slider_with_percentage(self):
        """Test Q2 (Price Elasticity) renders as slider with % display"""
        canvas_id = "960b1145-c272-45ca-b71e-61060aec02e6"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q2 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q2")
        assert q2["componentType"] == "slider"
        assert "Price Elasticity" in q2["label"]
        assert "sliderConfig" in q2
        assert q2["sliderConfig"]["unit"] == "%"
        print(f"✓ Q2 Price Elasticity is slider with config: {q2['sliderConfig']}")
    
    def test_desitw_q3_date_range(self):
        """Test Q3 (Demand Seasonality) renders as date-range picker"""
        canvas_id = "960b1145-c272-45ca-b71e-61060aec02e6"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q3 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q3")
        assert q3["componentType"] == "date-range"
        assert "Demand Seasonality" in q3["label"]
        print("✓ Q3 Demand Seasonality is date-range")
    
    def test_desitw_q4_radio_card_with_3_options(self):
        """Test Q4 (CAC) renders as radio-card with 3 options"""
        canvas_id = "960b1145-c272-45ca-b71e-61060aec02e6"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q4 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q4")
        assert q4["componentType"] == "radio-card"
        assert "options" in q4
        assert len(q4["options"]) == 3
        assert "Performance Marketing" in q4["options"]
        assert "SEO" in q4["options"]
        assert "Referrals" in q4["options"]
        print(f"✓ Q4 CAC is radio-card with options: {q4['options']}")
    
    def test_desitw_q6_tagify(self):
        """Test Q6 (Fan Loyalty) renders as tagify"""
        canvas_id = "960b1145-c272-45ca-b71e-61060aec02e6"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q6 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q6")
        assert q6["componentType"] == "tagify"
        assert "Fan Loyalty" in q6["label"]
        print("✓ Q6 Fan Loyalty is tagify")
    
    def test_desitw_q7_slider_0_to_100(self):
        """Test Q7 (Fraud Sensitivity) renders as slider with 0-100%"""
        canvas_id = "960b1145-c272-45ca-b71e-61060aec02e6"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q7 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q7")
        assert q7["componentType"] == "slider"
        assert "Fraud Sensitivity" in q7["label"]
        assert q7["sliderConfig"]["min"] == 0
        assert q7["sliderConfig"]["max"] == 100
        print(f"✓ Q7 Fraud Sensitivity is slider 0-100%: {q7['sliderConfig']}")
    
    def test_desitw_q8_tagify(self):
        """Test Q8 (Vibe Taxonomy) renders as tagify"""
        canvas_id = "960b1145-c272-45ca-b71e-61060aec02e6"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q8 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q8")
        assert q8["componentType"] == "tagify"
        assert "Vibe" in q8["label"]
        print("✓ Q8 Vibe Taxonomy is tagify")
    
    def test_desitw_q10_dropdown_with_4_options(self):
        """Test Q10 (Churn Trigger) renders as dropdown with 4 options"""
        canvas_id = "960b1145-c272-45ca-b71e-61060aec02e6"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q10 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q10")
        assert q10["componentType"] == "dropdown"
        assert "Churn Trigger" in q10["label"]
        assert "options" in q10
        assert len(q10["options"]) == 4
        assert "Latency" in q10["options"]
        assert "Payment Failure" in q10["options"]
        assert "Hidden Costs" in q10["options"]
        assert "UX Friction" in q10["options"]
        print(f"✓ Q10 Churn Trigger is dropdown with options: {q10['options']}")


class TestParserV4ResponseTypes:
    """Tests for parser v4 response type detection from keywords"""
    
    def test_parser_detects_slider_from_rate_keyword(self):
        """Parser should detect slider from 'rate' keyword"""
        sample = """Phase 1: Test
Context: Testing parser.

1. Sensitivity: Rate your tolerance for false positives.

Reasoning: This determines the threshold.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": sample,
            "client_name": "TEST_Parser_Slider"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "slider"
        print("✓ Parser detects slider from 'rate' keyword")
    
    def test_parser_detects_tagify_from_list_keyword(self):
        """Parser should detect tagify from 'list the' keyword"""
        sample = """Phase 1: Test
Context: Testing parser.

1. Keywords: List the primary attributes you want to tag.

Reasoning: Tagging is useful.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": sample,
            "client_name": "TEST_Parser_Tagify"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "tagify"
        print("✓ Parser detects tagify from 'list the' keyword")
    
    def test_parser_detects_date_range_from_window_keyword(self):
        """Parser should detect date-range from 'window' keyword"""
        sample = """Phase 1: Test
Context: Testing parser.

1. Seasonality: Select the peak window for your events.

Reasoning: Seasonal planning is critical.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": sample,
            "client_name": "TEST_Parser_DateRange"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "date-range"
        print("✓ Parser detects date-range from 'window' keyword")
    
    def test_parser_detects_dropdown_from_primary_reason_keyword(self):
        """Parser should detect dropdown from 'primary reason' keyword with options"""
        sample = """Phase 1: Test
Context: Testing parser.

1. Churn: What is the primary reason for drop-off?

Options:
- Latency
- Cost
- UX Issues

Reasoning: Understanding drop-off.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": sample,
            "client_name": "TEST_Parser_Dropdown"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "dropdown"
        assert "options" in q
        print("✓ Parser detects dropdown from 'primary reason' + options")


class TestWellnessEmpoweredCanvas:
    """Tests for Wellness Empowered canvas component types"""
    
    def test_wellness_canvas_exists_with_correct_structure(self):
        """Test Wellness Empowered canvas has correct structure"""
        canvas_id = "6e592e45-1475-4dbf-9bef-4cfec537d990"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        assert response.status_code == 200
        data = response.json()
        
        assert data["id"] == canvas_id
        assert "Wellness Empowered" in data["client_name"]
        assert data["section_count"] == 4
        assert data["question_count"] == 10
        print(f"✓ Wellness Empowered canvas found: {data['client_name']}")
    
    def test_wellness_q1_radio_card_4_options(self):
        """Test Q1 (Wellness Philosophy) is radio-card with 4 options"""
        canvas_id = "6e592e45-1475-4dbf-9bef-4cfec537d990"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q1 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q1")
        assert q1["componentType"] == "radio-card"
        assert "options" in q1
        assert len(q1["options"]) == 4
        print(f"✓ Q1 Wellness Philosophy is radio-card with {len(q1['options'])} options")
    
    def test_wellness_q2_date_range(self):
        """Test Q2 (User Persona Lifecycle) is date-range"""
        canvas_id = "6e592e45-1475-4dbf-9bef-4cfec537d990"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q2 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q2")
        assert q2["componentType"] == "date-range"
        print("✓ Q2 User Persona Lifecycle is date-range")
    
    def test_wellness_q5_tagify(self):
        """Test Q5 (Risk Mitigation) is tagify"""
        canvas_id = "6e592e45-1475-4dbf-9bef-4cfec537d990"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q5 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q5")
        assert q5["componentType"] == "tagify"
        print("✓ Q5 Risk Mitigation is tagify")
    
    def test_wellness_q7_dropdown(self):
        """Test Q7 (Demographic Nuance) is dropdown"""
        canvas_id = "6e592e45-1475-4dbf-9bef-4cfec537d990"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q7 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q7")
        assert q7["componentType"] == "dropdown"
        assert "options" in q7
        print(f"✓ Q7 Demographic Nuance is dropdown with {len(q7['options'])} options")
    
    def test_wellness_q9_slider_sensitivity(self):
        """Test Q9 (Privacy Tiering) is slider with sensitivity config"""
        canvas_id = "6e592e45-1475-4dbf-9bef-4cfec537d990"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q9 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q9")
        assert q9["componentType"] == "slider"
        assert "sliderConfig" in q9
        cfg = q9["sliderConfig"]
        assert cfg["min"] == 1
        assert cfg["max"] == 5
        assert cfg["step"] == 1
        # Check labels
        assert "labels" in cfg
        assert cfg["labels"].get("1") == "Conservative"
        assert cfg["labels"].get("5") == "Aggressive"
        print(f"✓ Q9 Privacy Tiering is slider with sensitivity labels: {cfg}")


class TestSeabridgeSustainabilityCanvas:
    """Tests for Seabridge Sustainability canvas component types"""
    
    def test_seabridge_canvas_exists_with_correct_structure(self):
        """Test Seabridge Sustainability canvas has correct structure"""
        canvas_id = "d6537bfc-dc09-46c4-8436-8c4a6ad2ce15"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        assert response.status_code == 200
        data = response.json()
        
        assert data["id"] == canvas_id
        assert "Seabridge Sustainability" in data["client_name"]
        assert data["section_count"] == 2
        assert data["question_count"] == 10
        print(f"✓ Seabridge Sustainability canvas found: {data['client_name']}")
    
    def test_seabridge_q1_date_range(self):
        """Test Q1 (Regulatory Horizon) is date-range"""
        canvas_id = "d6537bfc-dc09-46c4-8436-8c4a6ad2ce15"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q1 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q1")
        assert q1["componentType"] == "date-range"
        print("✓ Q1 Regulatory Horizon is date-range")
    
    def test_seabridge_q2_radio_card_5_options(self):
        """Test Q2 (Fleet Composition) is radio-card with 5 options"""
        canvas_id = "d6537bfc-dc09-46c4-8436-8c4a6ad2ce15"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q2 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q2")
        assert q2["componentType"] == "radio-card"
        assert "options" in q2
        assert len(q2["options"]) == 5
        print(f"✓ Q2 Fleet Composition is radio-card with 5 options: {q2['options']}")
    
    def test_seabridge_q5_slider_dollar(self):
        """Test Q5 (Carbon Price Exposure) is slider with dollar unit"""
        canvas_id = "d6537bfc-dc09-46c4-8436-8c4a6ad2ce15"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q5 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q5")
        assert q5["componentType"] == "slider"
        assert "sliderConfig" in q5
        cfg = q5["sliderConfig"]
        assert cfg["unit"] == "$"
        assert cfg["min"] == 0
        assert cfg["max"] == 1000000
        assert cfg["step"] == 10000
        print(f"✓ Q5 Carbon Price Exposure is slider with $ unit: {cfg}")
    
    def test_seabridge_q9_date_range(self):
        """Test Q9 (Reporting Lifecycle) is date-range"""
        canvas_id = "d6537bfc-dc09-46c4-8436-8c4a6ad2ce15"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q9 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q9")
        assert q9["componentType"] == "date-range"
        print("✓ Q9 Reporting Lifecycle is date-range")
    
    def test_seabridge_q10_radio_card(self):
        """Test Q10 (The 'Green' Premium) is radio-card"""
        canvas_id = "d6537bfc-dc09-46c4-8436-8c4a6ad2ce15"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q10 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q10")
        assert q10["componentType"] == "radio-card"
        assert "options" in q10
        print(f"✓ Q10 Green Premium is radio-card with {len(q10['options'])} options")


class TestChessGuruCanvas:
    """Tests for ChessGuru canvas component types with special slider configs"""
    
    def test_chessguru_canvas_exists_with_correct_structure(self):
        """Test ChessGuru canvas has correct structure"""
        canvas_id = "0e9abad4-556e-4b43-a973-fdfaa2ffff5d"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        assert response.status_code == 200
        data = response.json()
        
        assert data["id"] == canvas_id
        assert "ChessGuru" in data["client_name"]
        assert data["section_count"] == 5
        assert data["question_count"] == 10
        print(f"✓ ChessGuru canvas found: {data['client_name']}")
    
    def test_chessguru_q1_slider_elo(self):
        """Test Q1 (Skill Distribution) is slider with ELO unit (0-3000)"""
        canvas_id = "0e9abad4-556e-4b43-a973-fdfaa2ffff5d"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q1 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q1")
        assert q1["componentType"] == "slider"
        assert "sliderConfig" in q1
        cfg = q1["sliderConfig"]
        assert cfg["min"] == 0
        assert cfg["max"] == 3000
        assert cfg["step"] == 50
        assert cfg["unit"] == " ELO"
        print(f"✓ Q1 Skill Distribution is slider with ELO unit: {cfg}")
    
    def test_chessguru_q3_slider_minutes(self):
        """Test Q3 (Learning Velocity) is slider with min unit (0-120)"""
        canvas_id = "0e9abad4-556e-4b43-a973-fdfaa2ffff5d"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q3 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q3")
        assert q3["componentType"] == "slider"
        assert "sliderConfig" in q3
        cfg = q3["sliderConfig"]
        assert cfg["min"] == 0
        assert cfg["max"] == 120
        assert cfg["step"] == 5
        assert cfg["unit"] == " min"
        print(f"✓ Q3 Learning Velocity is slider with min unit: {cfg}")
    
    def test_chessguru_q5_slider_anticheat_labels(self):
        """Test Q5 (Anti-Cheat Threshold) is slider with Conservative/Aggressive labels"""
        canvas_id = "0e9abad4-556e-4b43-a973-fdfaa2ffff5d"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q5 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q5")
        assert q5["componentType"] == "slider"
        assert "sliderConfig" in q5
        cfg = q5["sliderConfig"]
        assert cfg["min"] == 1
        assert cfg["max"] == 5
        assert cfg["step"] == 1
        # Check labels
        assert "labels" in cfg
        assert cfg["labels"].get("1") == "Conservative"
        assert cfg["labels"].get("5") == "Aggressive"
        print(f"✓ Q5 Anti-Cheat Threshold has Conservative/Aggressive labels: {cfg}")
    
    def test_chessguru_q6_tagify(self):
        """Test Q6 (Opening Repertoire) is tagify"""
        canvas_id = "0e9abad4-556e-4b43-a973-fdfaa2ffff5d"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q6 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q6")
        assert q6["componentType"] == "tagify"
        print("✓ Q6 Opening Repertoire is tagify")
    
    def test_chessguru_q7_date_range(self):
        """Test Q7 (Content Lifecycle) is date-range"""
        canvas_id = "0e9abad4-556e-4b43-a973-fdfaa2ffff5d"
        response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
        data = response.json()
        
        q7 = next(q for s in data["config"]["sections"] for q in s["questions"] if q["id"] == "q7")
        assert q7["componentType"] == "date-range"
        print("✓ Q7 Content Lifecycle is date-range")


class TestAllCanvasAccessibility:
    """Tests that all 5 canvases are accessible by their IDs"""
    
    def test_all_five_canvases_accessible(self):
        """Test all 5 canvases are accessible via their IDs"""
        canvas_ids = [
            ("5b615e65-a2c8-406e-bf74-1ed92ffe9958", "Inditech"),
            ("960b1145-c272-45ca-b71e-61060aec02e6", "DesiTicketWala"),
            ("6e592e45-1475-4dbf-9bef-4cfec537d990", "Wellness Empowered"),
            ("d6537bfc-dc09-46c4-8436-8c4a6ad2ce15", "Seabridge Sustainability"),
            ("0e9abad4-556e-4b43-a973-fdfaa2ffff5d", "ChessGuru"),
        ]
        
        for canvas_id, expected_name in canvas_ids:
            response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
            assert response.status_code == 200, f"Canvas {expected_name} not accessible"
            data = response.json()
            assert expected_name in data["client_name"], f"Canvas {canvas_id} doesn't contain {expected_name}"
            print(f"✓ {expected_name} canvas accessible: {canvas_id}")
    
    def test_dashboard_shows_5_canvases(self):
        """Test dashboard endpoint returns exactly 5 canvases"""
        response = requests.get(f"{BASE_URL}/api/canvases")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 5, f"Expected 5 canvases, got {len(data)}"
        
        # Verify all expected canvases are present
        canvas_names = [c["client_name"] for c in data]
        assert any("Inditech" in n for n in canvas_names)
        assert any("DesiTicketWala" in n for n in canvas_names)
        assert any("Wellness Empowered" in n for n in canvas_names)
        assert any("Seabridge" in n for n in canvas_names)
        assert any("ChessGuru" in n for n in canvas_names)
        print(f"✓ Dashboard shows all 5 canvases: {canvas_names}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
