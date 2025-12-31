"""Test data validator"""
from agents.data_validator import DataValidator

validator = DataValidator()

# Test 1: Missing company name
test_job1 = {
    'title': 'AI Engineer',
    'company': '',
    'url': 'https://aws.amazon.com/jobs/ai-engineer',
    'location': 'Bangalore'
}
fixed1 = validator.validate_and_fix_job(test_job1, 'https://aws.amazon.com/careers')
print("Test 1 - Missing Company:")
print(f"  Company: '{fixed1['company']}'")
print(f"  URL: {fixed1['url']}")
print()

# Test 2: Invalid URL (company name in URL field)
test_job2 = {
    'title': 'Automation Engineer',
    'company': '',
    'url': 'Oracle Cloud Infrastructure',
    'location': 'Hyderabad'
}
fixed2 = validator.validate_and_fix_job(test_job2, 'https://oracle.com/careers')
print("Test 2 - Invalid URL (company name):")
print(f"  Company: '{fixed2['company']}'")
print(f"  URL: {fixed2['url']}")
print()

# Test 3: Location in company field
test_job3 = {
    'title': 'AI Engineer',
    'company': 'INDORE, Madhya Pradesh, India',
    'url': 'https://example.com/jobs',
    'location': ''
}
fixed3 = validator.validate_and_fix_job(test_job3, 'https://example.com/careers')
print("Test 3 - Location in Company Field:")
print(f"  Company: '{fixed3['company']}'")
print(f"  Location: '{fixed3['location']}'")
print(f"  URL: {fixed3['url']}")
print()

print("✅ Validator tests completed!")

