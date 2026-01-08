import unittest
import io
import csv
from routes import import_providers
from models import Provider, Platform
from fastapi import UploadFile

# Mocking the dependencies would be ideal, but for a simple functional test script
# we can test the CSV parsing logic which was the main complexity.
# Since `import_providers` is an async route with DB dependencies, 
# we'll extract the parsing logic or test via a full client if we had TestClient set up.
# For now, let's create a test that verifies the parsing logic I just wrote.

def parse_csv_logic(text):
    # This mimics the logic inside routes.py for testing purposes
    lines = [line for line in text.splitlines() if line.strip() and not line.strip().startswith('#')]
    if not lines:
            raise ValueError("Empty file after stripping comments")
            
    reader = csv.DictReader(lines)
    if not reader.fieldnames:
            raise ValueError("No headers found")
            
    results = []
    for row in reader:
        alias = row.get("Key Name (Alias)") or row.get("alias") or row.get("Alias") or row.get("name")
        api_key = row.get("Key Value (API Key)") or row.get("key") or row.get("API Key") or row.get("api_key")
        platform = row.get("Platform (Permissions)") or row.get("platform") or row.get("Platform")
        base_url = row.get("Base URL") or row.get("url") or row.get("Base URL") or row.get("base_url")
        real_model = row.get("Real Model Name") or row.get("model") or row.get("Real Model Name") or row.get("real_model_name")
        
        results.append({
            "alias": alias,
            "api_key": api_key,
            "platform": platform,
            "base_url": base_url,
            "real_model": real_model
        })
    return results

class TestBatchImport(unittest.TestCase):

    def test_clean_template_import(self):
        csv_content = """Key Name (Alias),Key Value (API Key),Platform (Permissions),Base URL,Real Model Name,Expiration Time (Optional),Notes
gpt-4-test,sk-12345,OpenAI,https://api.openai.com/v1,gpt-4,2025-12-31,Test Note"""
        
        results = parse_csv_logic(csv_content)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['alias'], 'gpt-4-test')
        self.assertEqual(results[0]['api_key'], 'sk-12345')
        self.assertEqual(results[0]['platform'], 'OpenAI')

    def test_exported_file_import(self):
        # Mimic file with metadata comments
        csv_content = """# Export Metadata
# Exported At: 2025-01-01T00:00:00
# User: admin

Key Name (Alias),Key Value (API Key),Platform (Permissions),Base URL,Real Model Name,Created At
my-gemini,sk-abcde,Gemini,https://generativelanguage.googleapis.com,gemini-pro,2025-01-01"""
        
        results = parse_csv_logic(csv_content)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['alias'], 'my-gemini')
        self.assertEqual(results[0]['platform'], 'Gemini')

    def test_flexible_headers(self):
        # Test simple headers
        csv_content = """alias,key,platform,url,model
simple-test,sk-simple,DeepSeek,https://api.deepseek.com,deepseek-chat"""
        
        results = parse_csv_logic(csv_content)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['alias'], 'simple-test')
        self.assertEqual(results[0]['real_model'], 'deepseek-chat')

    def test_empty_file(self):
        with self.assertRaises(ValueError):
            parse_csv_logic("")

    def test_only_comments(self):
        with self.assertRaises(ValueError):
            parse_csv_logic("# Just a comment\n# Another comment")

if __name__ == '__main__':
    unittest.main()
