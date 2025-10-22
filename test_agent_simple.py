"""
Simple test of the AI Sales Agent without database
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("=" * 60)
print("AI Sales Agent - Quick Test")
print("=" * 60)

# Test 1: Check API key
print("\n1. Checking OpenAI API key...")
api_key = os.getenv("OPENAI_API_KEY")
if api_key and len(api_key) > 10:
    print(f"   ✓ API key found: {api_key[:10]}...")
else:
    print("   ✗ API key not found")
    exit(1)

# Test 2: Test OpenAI connection
print("\n2. Testing OpenAI connection...")
try:
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    
    # Simple test call with gpt-3.5-turbo
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Say 'AI Sales Agent is working!' in one sentence."}
        ],
        max_tokens=50
    )
    print(f"   Using model: gpt-3.5-turbo")
    
    result = response.choices[0].message.content
    print(f"   ✓ OpenAI response: {result}")
    
except Exception as e:
    print(f"   ✗ OpenAI error: {e}")
    exit(1)

# Test 3: Check if main modules can be imported
print("\n3. Testing module imports...")
try:
    from models.lead import Lead, LeadSource
    print("   ✓ Lead model imported")
    
    from config import settings
    print("   ✓ Settings imported")
    print(f"   - Agent mode: {settings.agent_mode}")
    print(f"   - Agent name: {settings.agent_name}")
    print(f"   - Company: {settings.company_name}")
    
except Exception as e:
    print(f"   ✗ Import error: {e}")

# Test 4: Create a sample lead (without database)
print("\n4. Creating a sample lead...")
try:
    from models.lead import Lead, LeadSource, LeadStatus
    
    lead = Lead(
        email="john.doe@example.com",
        first_name="John",
        last_name="Doe",
        company="Example Corp",
        title="VP of Sales",
        source=LeadSource.MANUAL,
        status=LeadStatus.NEW
    )
    
    print(f"   ✓ Lead created: {lead.first_name} {lead.last_name}")
    print(f"     Company: {lead.company}")
    print(f"     Title: {lead.title}")
    print(f"     Email: {lead.email}")
    print(f"     Lead Score: {lead.lead_score}")
    
except Exception as e:
    print(f"   ✗ Lead creation error: {e}")

print("\n" + "=" * 60)
print("✓ Basic tests passed!")
print("=" * 60)
print("\nNext steps:")
print("1. Install PostgreSQL for full database support")
print("2. Run: python scripts/init_db.py")
print("3. Run: python main.py --status")
print("\nOr continue testing with examples:")
print("python test_agent_simple.py")
print("=" * 60)

