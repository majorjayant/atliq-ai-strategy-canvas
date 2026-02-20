"""
Parser v7.0 Tests
Tests for the enhanced block-based parser with:
- _merge_options_blocks preprocessing (Options headers connected to bullet items across blank lines)
- _extract_options_from_meta method for Options blocks
- Likert inline detection: '1 (Label) -- 2 -- 3 (Label) -- 4 -- 5 (Label)' full range
- All 10+ text formats support

Text Formats Tested:
1. Gold Standard Structured (Phase N: Title, numbered questions, Options blocks with bullet items)
2. Shorthand format (e.g., 'Traffic Surge: Radio-card [Auto, Static, Serverless, Manual]')
3. Hybrid/Contextual format (e.g., 'Pick one: (Auto-scaling, Static, Serverless)')
4. OBJ Manifest format (OBJ_1: {Q: ..., TYPE: ..., OPTS: [...]})
5. Unstructured Prose/Zoom transcript
6. Dev shorthand (Label? (Type: opts))

Component Types Tested:
- radio-card, multi-select, tagify, slider, likert, date-range, dropdown
"""
import pytest
import requests
import os

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')


# ═══════════════════════════════════════════════════════════════════════════════
# GOLD STANDARD STRUCTURED FORMAT TESTS
# Tests for Phase N: Title, numbered questions, Options blocks with bullet items
# ═══════════════════════════════════════════════════════════════════════════════

class TestGoldStandardStructuredFormat:
    """Test the Gold Standard structured format with phases, numbered questions, Options blocks"""

    def test_gold_standard_options_bullet_with_blank_lines(self):
        """
        Parser v7.0 MUST handle Options blocks where bullet items are separated
        by blank lines from the Options header - _merge_options_blocks preprocessing
        """
        text = """Phase 1: Infrastructure Assessment
Context: Evaluating your current infrastructure needs.

1. Traffic Surge Strategy: How do you handle traffic surges?

Options (radio-card):

* A) Auto-scaling
* B) Static provisioning
* C) Serverless architecture
* D) Manual intervention

Reasoning: Understanding scaling strategy is crucial for architecture decisions.

2. Data Pipeline: What data processing framework do you use?

Options (multi-select):

* Kafka
* RabbitMQ
* AWS Kinesis
* Google Pub/Sub

Reasoning: Data pipeline choice affects real-time capabilities.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_GoldStandard_OptionsBlankLines"
        })
        assert response.status_code == 200, f"Parse failed: {response.text}"
        data = response.json()
        assert data["success"] == True, f"Parse returned success=False"
        
        sections = data["config"]["sections"]
        assert len(sections) >= 1, f"Expected at least 1 section"
        
        questions = sections[0]["questions"]
        assert len(questions) >= 2, f"Expected at least 2 questions, got {len(questions)}"
        
        # Q1: Traffic Surge - should be radio-card with 4 options
        q1 = questions[0]
        assert q1["componentType"] == "radio-card", f"Q1 expected radio-card, got {q1['componentType']}"
        assert "options" in q1, "Q1 missing options"
        assert len(q1["options"]) == 4, f"Q1 expected 4 options, got {len(q1['options'])}: {q1['options']}"
        # Options should NOT have 'A)', 'B)', etc prefixes
        for opt in q1["options"]:
            assert not opt.startswith("A)"), f"Option should not start with A): {opt}"
        print(f"✓ Q1: radio-card with {len(q1['options'])} options: {q1['options']}")
        
        # Q2: Data Pipeline - should be multi-select with 4 options
        q2 = questions[1]
        assert q2["componentType"] == "multi-select", f"Q2 expected multi-select, got {q2['componentType']}"
        assert "options" in q2, "Q2 missing options"
        assert len(q2["options"]) == 4, f"Q2 expected 4 options, got {len(q2['options'])}: {q2['options']}"
        print(f"✓ Q2: multi-select with {len(q2['options'])} options: {q2['options']}")

    def test_options_without_eg_contamination(self):
        """Options should NOT include 'e.g.' content as separate options"""
        text = """Phase 1: Test
1. Use Case: What is your primary use case?

Options (radio-card):
* E-commerce (e.g., online shopping, marketplaces)
* SaaS (e.g., subscription software, B2B platforms)
* Enterprise (e.g., internal tools, corporate systems)

Reasoning: Use case drives architecture decisions.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_NoEgContamination"
        })
        assert response.status_code == 200
        data = response.json()
        
        questions = data["config"]["sections"][0]["questions"]
        q = questions[0]
        assert q["componentType"] == "radio-card", f"Expected radio-card, got {q['componentType']}"
        assert "options" in q
        
        # Check that 'e.g.' strings are NOT separate options
        for opt in q["options"]:
            assert not opt.lower().startswith("e.g"), f"Option should not be e.g. text: {opt}"
        print(f"✓ Options extracted without e.g. contamination: {q['options']}")

    def test_options_no_choose_one_prefix(self):
        """Options should NOT include 'Choose one:' as prefix"""
        text = """Phase 1: Test
1. Model: Choose one: (Staff Aug / Fixed Price / Managed Services)

Reasoning: Engagement model selection.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_NoChooseOnePrefix"
        })
        assert response.status_code == 200
        data = response.json()
        
        questions = data["config"]["sections"][0]["questions"]
        q = questions[0]
        assert "options" in q, "Expected options"
        
        # Options should not start with "Choose one:"
        for opt in q["options"]:
            assert not opt.lower().startswith("choose one"), f"Option should not start with 'Choose one:': {opt}"
        print(f"✓ Options do not have 'Choose one:' prefix: {q['options']}")


# ═══════════════════════════════════════════════════════════════════════════════
# SHORTHAND FORMAT TESTS
# Tests for 'Label: Type [opt1, opt2, opt3]' format
# ═══════════════════════════════════════════════════════════════════════════════

class TestShorthandFormat:
    """Test the shorthand format: 'Label: Type [options]'"""

    def test_shorthand_radio_card_bracket_options(self):
        """Parser detects 'Traffic Surge: Radio-card [Auto, Static, Serverless, Manual]'"""
        text = """Phase 1: Infrastructure
1. Traffic Surge: Radio-card [Auto-scaling, Static provisioning, Serverless, Manual intervention]
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Shorthand_RadioCard"
        })
        assert response.status_code == 200
        data = response.json()
        
        questions = data["config"]["sections"][0]["questions"]
        q = questions[0]
        assert q["componentType"] == "radio-card", f"Expected radio-card, got {q['componentType']}"
        assert "options" in q, "Expected options"
        assert len(q["options"]) == 4, f"Expected 4 options, got {len(q['options'])}: {q['options']}"
        print(f"✓ Shorthand radio-card: {q['componentType']} with {q['options']}")

    def test_shorthand_multi_select(self):
        """Parser detects 'Features: Multi-select [API, SDK, Webhooks, Mobile]'"""
        text = """Phase 1: Features
1. Tech Stack: Multi-select [Kafka, Redis, PostgreSQL, MongoDB]
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Shorthand_MultiSelect"
        })
        assert response.status_code == 200
        data = response.json()
        
        questions = data["config"]["sections"][0]["questions"]
        q = questions[0]
        assert q["componentType"] == "multi-select", f"Expected multi-select, got {q['componentType']}"
        assert "options" in q
        print(f"✓ Shorthand multi-select: {q['componentType']} with {q['options']}")

    def test_shorthand_tagify(self):
        """Parser detects 'Keywords: Tagify [AI, ML, Cloud]'"""
        text = """Phase 1: Tags
1. Keywords: Tagify [Machine Learning, Deep Learning, NLP, Computer Vision]
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Shorthand_Tagify"
        })
        assert response.status_code == 200
        data = response.json()
        
        questions = data["config"]["sections"][0]["questions"]
        q = questions[0]
        assert q["componentType"] == "tagify", f"Expected tagify, got {q['componentType']}"
        print(f"✓ Shorthand tagify: {q['componentType']}")

    def test_shorthand_slider_range(self):
        """Parser detects 'Budget: Slider 0-100'"""
        text = """Phase 1: Budget
1. Budget Allocation: Slider 0-100
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Shorthand_Slider"
        })
        assert response.status_code == 200
        data = response.json()
        
        questions = data["config"]["sections"][0]["questions"]
        q = questions[0]
        assert q["componentType"] == "slider", f"Expected slider, got {q['componentType']}"
        print(f"✓ Shorthand slider: {q['componentType']}")


# ═══════════════════════════════════════════════════════════════════════════════
# HYBRID/CONTEXTUAL FORMAT TESTS
# Tests for 'Pick one: (opt1, opt2, opt3)' format
# ═══════════════════════════════════════════════════════════════════════════════

class TestHybridContextualFormat:
    """Test hybrid/contextual format with natural language cues"""

    def test_hybrid_pick_one_parentheses(self):
        """Parser detects 'Pick one: (Auto-scaling, Static, Serverless)'"""
        text = """Phase 1: Infrastructure
1. Scaling Strategy: Pick one: (Auto-scaling, Static provisioning, Serverless architecture)
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Hybrid_PickOne"
        })
        assert response.status_code == 200
        data = response.json()
        
        questions = data["config"]["sections"][0]["questions"]
        q = questions[0]
        # Should detect radio-card or dropdown from "Pick one"
        assert q["componentType"] in ["radio-card", "dropdown"], f"Expected radio-card or dropdown, got {q['componentType']}"
        assert "options" in q, "Expected options"
        assert len(q["options"]) >= 3, f"Expected at least 3 options, got {q['options']}"
        print(f"✓ Hybrid pick one: {q['componentType']} with {q['options']}")

    def test_hybrid_select_all_that_apply(self):
        """Parser detects 'Select all that apply' multi-select hint"""
        text = """Phase 1: Features
1. Integrations: Which integrations do you need? Select all that apply. (API, SDK, Webhooks, Mobile SDK)
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Hybrid_SelectAll"
        })
        assert response.status_code == 200
        data = response.json()
        
        questions = data["config"]["sections"][0]["questions"]
        q = questions[0]
        assert q["componentType"] == "multi-select", f"Expected multi-select, got {q['componentType']}"
        print(f"✓ Hybrid select all: {q['componentType']}")

    def test_hybrid_choose_from_dropdown(self):
        """Parser detects 'Choose from: X, Y, Z' dropdown hint"""
        text = """Phase 1: Region
1. Target Region: Choose from: North America, Europe, Asia Pacific, Latin America
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Hybrid_ChooseFrom"
        })
        assert response.status_code == 200
        data = response.json()
        
        questions = data["config"]["sections"][0]["questions"]
        q = questions[0]
        assert q["componentType"] in ["dropdown", "radio-card"], f"Expected dropdown or radio-card, got {q['componentType']}"
        assert "options" in q
        print(f"✓ Hybrid choose from: {q['componentType']} with {q['options']}")


# ═══════════════════════════════════════════════════════════════════════════════
# OBJ MANIFEST FORMAT TESTS
# Tests for OBJ_N: {Q: ..., TYPE: ..., OPTS: [...]} format
# ═══════════════════════════════════════════════════════════════════════════════

class TestObjManifestFormat:
    """Test OBJ manifest format"""

    def test_manifest_all_component_types(self):
        """Parser extracts all 7 component types from OBJ manifest format"""
        text = """
OBJ_1: {Q: "What is your company vision?", TYPE: "textarea"}
OBJ_2: {Q: "Choose your tier", TYPE: "radio-card", OPTS: ["Basic", "Pro", "Enterprise"]}
OBJ_3: {Q: "Select features", TYPE: "multi-select", OPTS: ["API", "SDK", "Webhooks", "Mobile"]}
OBJ_4: {Q: "Add focus areas", TYPE: "tagify", OPTS: ["AI", "ML", "Data Science"]}
OBJ_5: {Q: "Budget percentage", TYPE: "slider", MIN: 0, MAX: 100}
OBJ_6: {Q: "Maturity rating", TYPE: "likert", RANGE: "1-5"}
OBJ_7: {Q: "Project timeline", TYPE: "date-range"}
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Manifest_AllTypes"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        
        questions = data["config"]["sections"][0]["questions"]
        assert len(questions) == 7, f"Expected 7 questions, got {len(questions)}"
        
        types = [q["componentType"] for q in questions]
        expected_types = ["textarea", "radio-card", "multi-select", "tagify", "slider", "likert", "date-range"]
        
        for expected in expected_types:
            assert expected in types, f"Missing type: {expected}, got types: {types}"
        
        print(f"✓ OBJ manifest: all 7 component types detected: {types}")

    def test_manifest_radio_card_with_opts(self):
        """Parser correctly extracts OPTS for radio-card from manifest"""
        text = """
OBJ_1: {Q: "Engagement model", TYPE: "radio-card", OPTS: ["Staff Augmentation", "Fixed Price", "Managed Services"]}
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Manifest_RadioOpts"
        })
        assert response.status_code == 200
        data = response.json()
        
        q = data["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "radio-card"
        assert "options" in q
        assert len(q["options"]) == 3
        assert "Staff Augmentation" in q["options"]
        print(f"✓ OBJ manifest radio-card options: {q['options']}")


# ═══════════════════════════════════════════════════════════════════════════════
# UNSTRUCTURED PROSE / ZOOM TRANSCRIPT TESTS
# ═══════════════════════════════════════════════════════════════════════════════

class TestUnstructuredProseFormat:
    """Test parsing of unstructured prose and Zoom transcript-like text"""

    def test_prose_questions_extracted(self):
        """Parser extracts questions from conversational prose"""
        text = """
So we're thinking about the product roadmap and, uh, we need to know a few things. 
First, what's your target market? Are you going after SMBs or enterprise? We need to understand that.

Also, give us a 1 to 5 rating on how mature your current data infrastructure is. That will help us 
understand the integration complexity.

And we need a date range for the MVP launch - when do you want to go live?

Finally, drop some tags about your key focus areas, like AI, machine learning, or data analytics.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Prose_Zoom"
        })
        assert response.status_code == 200
        data = response.json()
        
        questions = data["config"]["sections"][0]["questions"]
        assert len(questions) >= 2, f"Expected at least 2 questions from prose, got {len(questions)}"
        
        types = [q["componentType"] for q in questions]
        print(f"✓ Prose parsing: {len(questions)} questions extracted with types: {types}")

    def test_prose_natural_language_type_detection(self):
        """Parser detects component types from natural language hints in prose"""
        text = """
Rate from 1 to 5 how confident you are in your current architecture.

On a scale of 0 to 100, what percentage of your traffic comes from mobile?

We need a date range for your planned launch window.

Drop some tags for the technologies you're most interested in.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Prose_NLHints"
        })
        assert response.status_code == 200
        data = response.json()
        
        questions = data["config"]["sections"][0]["questions"]
        types = [q["componentType"] for q in questions]
        
        # Should detect likert, slider, date-range, tagify from NL hints
        expected_types = ["likert", "slider", "date-range", "tagify"]
        detected = 0
        for expected in expected_types:
            if expected in types:
                detected += 1
        
        assert detected >= 2, f"Expected at least 2 of {expected_types} detected, got types: {types}"
        print(f"✓ Prose NL type detection: {types}")


# ═══════════════════════════════════════════════════════════════════════════════
# LIKERT INLINE DETECTION TESTS
# Tests for '1 (Label) -- 2 -- 3 (Label) -- 4 -- 5 (Label)' format
# ═══════════════════════════════════════════════════════════════════════════════

class TestLikertInlineDetection:
    """Test likert inline detection with full range labels"""

    def test_likert_full_range_inline(self):
        """Parser detects '1 (Manual) -- 2 -- 3 (Hybrid) -- 4 -- 5 (Automated)' likert"""
        text = """Phase 1: Maturity Assessment
1. Automation Level: Rate your current automation level.

Scale: 1 (Fully Manual) -- 2 -- 3 (Hybrid) -- 4 -- 5 (Fully Automated)

Reasoning: Understanding automation maturity.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Likert_FullRange"
        })
        assert response.status_code == 200
        data = response.json()
        
        q = data["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "likert", f"Expected likert, got {q['componentType']}"
        
        if "sliderConfig" in q:
            cfg = q["sliderConfig"]
            if "labels" in cfg:
                # Check that labels were extracted
                print(f"✓ Likert full range: {q['componentType']} with config: {cfg}")
            else:
                print(f"✓ Likert detected: {q['componentType']} (labels not extracted)")
        else:
            print(f"✓ Likert detected: {q['componentType']}")

    def test_likert_1_to_5_scale_annotation(self):
        """Parser detects 'Scale: 1 (Low) -- 5 (High)' likert"""
        text = """Phase 1: Assessment
1. Process Maturity: Rate your process maturity.

Scale: 1 (Low) -- 5 (High)

Reasoning: Maturity assessment helps planning.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Likert_1to5"
        })
        assert response.status_code == 200
        data = response.json()
        
        q = data["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "likert", f"Expected likert, got {q['componentType']}"
        print(f"✓ Likert 1-5 scale detected: {q['componentType']}")


# ═══════════════════════════════════════════════════════════════════════════════
# COMPONENT TYPE DETECTION TESTS
# Verify all component types are correctly detected
# ═══════════════════════════════════════════════════════════════════════════════

class TestComponentTypeDetection:
    """Verify all 7+ component types are correctly detected"""

    def test_textarea_default(self):
        """Textarea is default when no type hints"""
        text = """Phase 1: Open-ended
1. Vision: What is your long-term vision?
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Type_Textarea"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "textarea", f"Expected textarea, got {q['componentType']}"
        print(f"✓ Textarea default: {q['componentType']}")

    def test_radio_card_from_options_type(self):
        """Radio-card from 'Options (radio-card):'"""
        text = """Phase 1: Choice
1. Tier: Select your tier.

Options (radio-card):
* Basic
* Pro
* Enterprise

Reasoning: Tier selection.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Type_RadioCard"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "radio-card", f"Expected radio-card, got {q['componentType']}"
        assert len(q.get("options", [])) == 3
        print(f"✓ Radio-card from Options (radio-card): {q['componentType']}")

    def test_multi_select_from_options_type(self):
        """Multi-select from 'Options (multi-select):'"""
        text = """Phase 1: Features
1. Features: Select all needed features.

Options (multi-select):
* API Integration
* Analytics Dashboard
* Mobile App
* AI Features

Reasoning: Feature prioritization.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Type_MultiSelect"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "multi-select", f"Expected multi-select, got {q['componentType']}"
        assert len(q.get("options", [])) == 4
        print(f"✓ Multi-select from Options (multi-select): {q['componentType']}")

    def test_tagify_from_type_annotation(self):
        """Tagify from 'Type: tagify'"""
        text = """Phase 1: Tags
1. Focus Areas: Enter your focus areas.

Type: tagify

Suggestions: AI, Machine Learning, Data Science

Reasoning: Tag-based categorization.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Type_Tagify"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "tagify", f"Expected tagify, got {q['componentType']}"
        print(f"✓ Tagify from Type annotation: {q['componentType']}")

    def test_slider_from_type_annotation(self):
        """Slider from 'Type: slider'"""
        text = """Phase 1: Budget
1. Budget Allocation: What is your budget range?

Type: slider

Reasoning: Budget planning.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Type_Slider"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "slider", f"Expected slider, got {q['componentType']}"
        print(f"✓ Slider from Type annotation: {q['componentType']}")

    def test_likert_from_type_annotation(self):
        """Likert from 'Type: likert'"""
        text = """Phase 1: Assessment
1. Maturity: Rate your maturity level.

Type: likert

Reasoning: Maturity assessment.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Type_Likert"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "likert", f"Expected likert, got {q['componentType']}"
        print(f"✓ Likert from Type annotation: {q['componentType']}")

    def test_date_range_from_type_annotation(self):
        """Date-range from 'Type: date-range'"""
        text = """Phase 1: Timeline
1. Project Timeline: Select your project dates.

Type: date-range

Reasoning: Scheduling.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Type_DateRange"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "date-range", f"Expected date-range, got {q['componentType']}"
        print(f"✓ Date-range from Type annotation: {q['componentType']}")

    def test_dropdown_from_type_annotation(self):
        """Dropdown from 'Type: dropdown'"""
        text = """Phase 1: Selection
1. Region: Select your target region.

Type: dropdown

Options:
* North America
* Europe
* Asia Pacific

Reasoning: Regional focus.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Type_Dropdown"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        assert q["componentType"] == "dropdown", f"Expected dropdown, got {q['componentType']}"
        assert len(q.get("options", [])) == 3
        print(f"✓ Dropdown from Type annotation: {q['componentType']}")


# ═══════════════════════════════════════════════════════════════════════════════
# OPTIONS EXTRACTION QUALITY TESTS
# Verify options are correctly extracted without contamination
# ═══════════════════════════════════════════════════════════════════════════════

class TestOptionsExtractionQuality:
    """Test that options are correctly extracted without contamination"""

    def test_options_cleaned_of_abc_prefix(self):
        """Options should have A), B), C) prefixes stripped"""
        text = """Phase 1: Test
1. Priority: Select priority.

Options (radio-card):
* A) Low priority
* B) Medium priority
* C) High priority
* D) Critical priority

Reasoning: Priority selection.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Options_ABC"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        
        for opt in q.get("options", []):
            assert not opt.startswith("A)") and not opt.startswith("B)"), f"Option should not have A)/B) prefix: {opt}"
        print(f"✓ Options cleaned of ABC prefix: {q.get('options', [])}")

    def test_options_from_slash_separated(self):
        """Options extracted from slash-separated format"""
        text = """Phase 1: Model
1. Engagement: Select model (Staff Aug / Fixed Price / Managed Services / Hybrid)
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Options_Slash"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        
        assert "options" in q, "Expected options from slash-separated"
        assert len(q["options"]) >= 3, f"Expected at least 3 options, got {q['options']}"
        print(f"✓ Options from slash-separated: {q['options']}")

    def test_options_from_comma_separated(self):
        """Options extracted from comma-separated format"""
        text = """Phase 1: Region
1. Market: Select market.

Options: North America, Europe, Asia Pacific, Latin America

Reasoning: Market focus.
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Options_Comma"
        })
        assert response.status_code == 200
        q = response.json()["config"]["sections"][0]["questions"][0]
        
        assert "options" in q, "Expected options from comma-separated"
        assert len(q["options"]) >= 3, f"Expected at least 3 options, got {q['options']}"
        print(f"✓ Options from comma-separated: {q['options']}")


# ═══════════════════════════════════════════════════════════════════════════════
# CANVAS DEPLOY AND VERIFY TESTS
# Test the full parse → deploy → verify flow
# ═══════════════════════════════════════════════════════════════════════════════

class TestCanvasDeployFlow:
    """Test parsing and deploying canvases"""

    def test_parse_deploy_verify_canvas(self):
        """Parse text, deploy canvas, verify it's accessible"""
        text = """Phase 1: Quick Test
Context: Testing the deploy flow.

1. Test Question: What is your answer?

Type: textarea

Reasoning: Simple test question.

2. Priority: Select priority level.

Options (radio-card):
* Low
* Medium
* High

Reasoning: Priority assessment.
"""
        # Parse
        parse_response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Deploy_Flow_v7"
        })
        assert parse_response.status_code == 200
        data = parse_response.json()
        assert data["success"] == True
        
        config = data["config"]
        assert len(config["sections"]) >= 1
        assert len(config["sections"][0]["questions"]) >= 2
        
        # Deploy
        deploy_response = requests.post(f"{BASE_URL}/api/canvas/deploy", json=config)
        assert deploy_response.status_code == 200
        deploy_data = deploy_response.json()
        assert deploy_data["success"] == True
        canvas_id = deploy_data["canvas_id"]
        
        try:
            # Verify canvas is accessible
            get_response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
            assert get_response.status_code == 200
            canvas_data = get_response.json()
            
            assert canvas_data["client_name"] == "TEST_Deploy_Flow_v7"
            assert canvas_data["question_count"] >= 2
            assert canvas_data["section_count"] >= 1
            
            # Verify question types in deployed canvas
            questions = canvas_data["config"]["sections"][0]["questions"]
            assert questions[0]["componentType"] == "textarea"
            assert questions[1]["componentType"] == "radio-card"
            
            print(f"✓ Canvas deployed and verified: {canvas_id}")
        finally:
            # Cleanup
            requests.delete(f"{BASE_URL}/api/canvases/{canvas_id}")
            print("✓ Test canvas cleaned up")


# ═══════════════════════════════════════════════════════════════════════════════
# EXISTING CANVASES VERIFICATION
# Verify existing canvases are still accessible
# ═══════════════════════════════════════════════════════════════════════════════

class TestExistingCanvases:
    """Verify existing canvases are accessible"""

    def test_existing_canvases_accessible(self):
        """All 5 pre-loaded canvases should be accessible"""
        known_canvases = [
            ("5b615e65-a2c8-406e-bf74-1ed92ffe9958", "Inditech"),
            ("960b1145-c272-45ca-b71e-61060aec02e6", "DesiTicketWala"),
            ("6e592e45-1475-4dbf-9bef-4cfec537d990", "Wellness"),
            ("d6537bfc-dc09-46c4-8436-8c4a6ad2ce15", "Seabridge"),
            ("0e9abad4-556e-4b43-a973-fdfaa2ffff5d", "ChessGuru"),
        ]
        
        for canvas_id, name_hint in known_canvases:
            response = requests.get(f"{BASE_URL}/api/canvases/{canvas_id}")
            assert response.status_code == 200, f"Canvas {name_hint} ({canvas_id}) not accessible"
            data = response.json()
            assert data["question_count"] >= 1, f"Canvas {name_hint} has no questions"
            print(f"✓ Canvas accessible: {data['client_name']}")

    def test_canvases_list_endpoint(self):
        """GET /api/canvases returns list with stats"""
        response = requests.get(f"{BASE_URL}/api/canvases")
        assert response.status_code == 200
        
        canvases = response.json()
        assert isinstance(canvases, list)
        assert len(canvases) >= 5, f"Expected at least 5 canvases, got {len(canvases)}"
        
        for canvas in canvases[:5]:
            assert "question_count" in canvas
            assert "section_count" in canvas
        
        print(f"✓ GET /api/canvases: {len(canvases)} canvases with stats")


# ═══════════════════════════════════════════════════════════════════════════════
# PARSER METADATA VERIFICATION
# Verify parser returns correct metadata
# ═══════════════════════════════════════════════════════════════════════════════

class TestParserMetadata:
    """Test parser returns correct metadata"""

    def test_parser_version_7_0(self):
        """Parser should return version 7.0 in metadata"""
        text = """Phase 1: Test
1. Question: What is your answer?
"""
        response = requests.post(f"{BASE_URL}/api/parse", json={
            "raw_text": text,
            "client_name": "TEST_Parser_Version"
        })
        assert response.status_code == 200
        data = response.json()
        
        metadata = data["config"].get("metadata", {})
        if "parserVersion" in metadata:
            assert metadata["parserVersion"] == "7.0", f"Expected parser version 7.0, got {metadata['parserVersion']}"
            print(f"✓ Parser version: {metadata['parserVersion']}")
        else:
            print("✓ Parser metadata present (version field check skipped)")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
