import requests
import json
from typing import List, Dict, Any
import os
from dotenv import load_dotenv

load_dotenv()

class AIService:
    def __init__(self):
        # Using Hugging Face's API
        self.hf_api_key = os.getenv("HUGGINGFACE_API_KEY")
        
        # Using a text generation model that's better for SQL and general text tasks
        self.text_model_url = "https://api-inference.huggingface.co/models/microsoft/DialoGPT-medium"
        
        # Check if API key is available
        if not self.hf_api_key:
            print("Warning: HUGGINGFACE_API_KEY not found. Using fallback logic.")
        else:
            print("Hugging Face API key loaded successfully!")
    
    def translate_to_sql(self, user_prompt: str) -> str:
        """
        Translate natural language prompt to SQL query using Hugging Face API
        """
        # If no API key, use fallback
        if not self.hf_api_key:
            return self._fallback_sql(user_prompt)
        
        try:
            headers = {"Authorization": f"Bearer {self.hf_api_key}"}
            
            # Create a detailed prompt for SQL generation
            sql_prompt = f"""
Task: Convert the following natural language query to SQL.

Database Schema:
Table: projects
Columns: id (integer), name (text), description (text), technology (text), status (text), created_at (datetime), updated_at (datetime)

User Query: "{user_prompt}"

Rules:
- Use exact technology names: 'React', 'Vue.js', 'Angular', 'Django', 'FastAPI'
- Use exact status names: 'active', 'completed', 'in_progress'
- For counting, use COUNT(*) as count
- For "how many" questions, use COUNT(*)
- Only return the SQL query, nothing else

SQL:"""
            
            payload = {
                "inputs": sql_prompt,
                "parameters": {
                    "max_new_tokens": 100,
                    "temperature": 0.1,
                    "do_sample": True,
                    "stop": ["\n\n", "User:", "Task:"]
                }
            }
            
            response = requests.post(self.text_model_url, headers=headers, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                
                if isinstance(result, list) and len(result) > 0:
                    generated_text = result[0].get('generated_text', '')
                    # Extract SQL query from the generated text
                    sql_query = self._extract_sql_from_response(generated_text, sql_prompt)
                    
                    # Validate and clean the SQL
                    cleaned_sql = self._validate_and_clean_sql(sql_query)
                    return cleaned_sql if cleaned_sql else self._fallback_sql(user_prompt)
                else:
                    print("No results from Hugging Face API")
                    return self._fallback_sql(user_prompt)
            else:
                print(f"Hugging Face API error: {response.status_code} - {response.text}")
                return self._fallback_sql(user_prompt)
                
        except Exception as e:
            print(f"Error calling Hugging Face API: {e}")
            return self._fallback_sql(user_prompt)
    
    def _extract_sql_from_response(self, generated_text: str, original_prompt: str) -> str:
        """Extract SQL query from the generated response"""
        # Remove the original prompt from the response
        if original_prompt in generated_text:
            generated_text = generated_text.replace(original_prompt, "").strip()
        
        # Look for SQL keywords and extract the query
        lines = generated_text.split('\n')
        sql_lines = []
        
        for line in lines:
            line = line.strip()
            if line and (line.upper().startswith('SELECT') or 
                        ('SELECT' in line.upper() and len(sql_lines) == 0)):
                sql_lines.append(line)
            elif sql_lines and line and not line.startswith('--'):
                # Continue building the SQL if we've started
                sql_lines.append(line)
            elif sql_lines:
                # Stop at first empty line or comment after starting SQL
                break
        
        if sql_lines:
            return ' '.join(sql_lines)
        
        # If no clear SQL found, look for SELECT anywhere in the text
        for line in lines:
            if 'SELECT' in line.upper():
                return line.strip()
        
        return ""
    
    def _validate_and_clean_sql(self, sql: str) -> str:
        """Validate and clean the generated SQL"""
        if not sql:
            return ""
        
        # Remove extra whitespace and normalize
        sql = ' '.join(sql.split())
        
        # Must start with SELECT
        if not sql.upper().startswith('SELECT'):
            return ""
        
        # Must contain FROM projects
        if 'FROM projects' not in sql.upper() and 'FROM `projects`' not in sql.upper():
            return ""
        
        # Remove any trailing semicolons or periods
        sql = sql.rstrip(';.')
        
        # Basic validation - ensure it looks like a valid SQL query
        if 'SELECT' in sql.upper() and 'FROM' in sql.upper():
            return sql
        
        return ""
    
    def _fallback_sql(self, user_prompt: str) -> str:
        """Fallback SQL generation when API fails or is unavailable"""
        prompt_lower = user_prompt.lower()
        
        if "react" in prompt_lower and "project" in prompt_lower:
            if "count" in prompt_lower or "how many" in prompt_lower:
                return "SELECT COUNT(*) as count FROM projects WHERE technology = 'React'"
            else:
                return "SELECT * FROM projects WHERE technology = 'React'"
        elif "vue" in prompt_lower and "project" in prompt_lower:
            if "count" in prompt_lower or "how many" in prompt_lower:
                return "SELECT COUNT(*) as count FROM projects WHERE technology = 'Vue.js'"
            else:
                return "SELECT * FROM projects WHERE technology = 'Vue.js'"
        elif "angular" in prompt_lower and "project" in prompt_lower:
            if "count" in prompt_lower or "how many" in prompt_lower:
                return "SELECT COUNT(*) as count FROM projects WHERE technology = 'Angular'"
            else:
                return "SELECT * FROM projects WHERE technology = 'Angular'"
        elif "django" in prompt_lower and "project" in prompt_lower:
            if "count" in prompt_lower or "how many" in prompt_lower:
                return "SELECT COUNT(*) as count FROM projects WHERE technology = 'Django'"
            else:
                return "SELECT * FROM projects WHERE technology = 'Django'"
        elif "fastapi" in prompt_lower and "project" in prompt_lower:
            if "count" in prompt_lower or "how many" in prompt_lower:
                return "SELECT COUNT(*) as count FROM projects WHERE technology = 'FastAPI'"
            else:
                return "SELECT * FROM projects WHERE technology = 'FastAPI'"
        elif "active" in prompt_lower or "running" in prompt_lower:
            if "count" in prompt_lower or "how many" in prompt_lower:
                return "SELECT COUNT(*) as count FROM projects WHERE status = 'active'"
            else:
                return "SELECT * FROM projects WHERE status = 'active'"
        elif "completed" in prompt_lower:
            if "count" in prompt_lower or "how many" in prompt_lower:
                return "SELECT COUNT(*) as count FROM projects WHERE status = 'completed'"
            else:
                return "SELECT * FROM projects WHERE status = 'completed'"
        elif "all" in prompt_lower or "list" in prompt_lower:
            if "count" in prompt_lower or "how many" in prompt_lower:
                return "SELECT COUNT(*) as count FROM projects"
            else:
                return "SELECT * FROM projects"
        else:
            return "SELECT * FROM projects LIMIT 10"
    
    def humanize_response(self, query_result: List[Dict[str, Any]], original_prompt: str) -> str:
        """
        Convert database query results into human-readable response using Hugging Face API
        """
        if not query_result:
            return "No projects found matching your criteria."
        
        # If no API key, use fallback
        if not self.hf_api_key:
            return self._fallback_humanize(query_result, original_prompt)
        
        try:
            headers = {"Authorization": f"Bearer {self.hf_api_key}"}
            
            # Prepare data summary for the AI
            data_summary = self._prepare_data_summary(query_result)
            
            # Create prompt for humanizing response
            humanize_prompt = f"""
Task: Convert this database query result into a natural, friendly response.

User's original question: "{original_prompt}"

Database result: {data_summary}

Instructions:
- Write a natural, conversational response
- Include the key information from the data
- Be friendly and helpful
- Keep it concise but informative
- Use phrases like "We have X projects" or "Here are the projects"

Response:"""
            
            payload = {
                "inputs": humanize_prompt,
                "parameters": {
                    "max_new_tokens": 200,
                    "temperature": 0.7,
                    "do_sample": True,
                    "stop": ["\n\nTask:", "User:", "\n\n\n"]
                }
            }
            
            response = requests.post(self.text_model_url, headers=headers, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                
                if isinstance(result, list) and len(result) > 0:
                    generated_text = result[0].get('generated_text', '')
                    # Extract the humanized response
                    humanized = self._extract_humanized_response(generated_text, humanize_prompt)
                    
                    if humanized and len(humanized) > 10:  # Ensure we got a meaningful response
                        return humanized
                    else:
                        return self._fallback_humanize(query_result, original_prompt)
                else:
                    return self._fallback_humanize(query_result, original_prompt)
            else:
                print(f"Hugging Face API error for humanization: {response.status_code}")
                return self._fallback_humanize(query_result, original_prompt)
                
        except Exception as e:
            print(f"Error calling Hugging Face API for humanization: {e}")
            return self._fallback_humanize(query_result, original_prompt)
    
    def _prepare_data_summary(self, query_result: List[Dict[str, Any]]) -> str:
        """Prepare a concise summary of query results for the AI"""
        if not query_result:
            return "No data found"
        
        # Handle count queries
        if len(query_result) == 1 and 'count' in query_result[0]:
            return f"Count result: {query_result[0]['count']} projects"
        
        # Handle regular queries
        count = len(query_result)
        if count == 1:
            project = query_result[0]
            return f"1 project: {project.get('name', 'Unknown')} (Technology: {project.get('technology', 'Unknown')}, Status: {project.get('status', 'Unknown')})"
        else:
            summary = f"{count} projects found"
            if count <= 3:
                project_list = []
                for project in query_result:
                    project_list.append(f"{project.get('name', 'Unknown')} ({project.get('technology', 'Unknown')})")
                summary += ": " + ", ".join(project_list)
            else:
                # Show first 2 projects
                project_list = []
                for project in query_result[:2]:
                    project_list.append(f"{project.get('name', 'Unknown')} ({project.get('technology', 'Unknown')})")
                summary += f": {', '.join(project_list)} and {count - 2} more"
            
            return summary
    
    def _extract_humanized_response(self, generated_text: str, original_prompt: str) -> str:
        """Extract the humanized response from generated text"""
        # Remove the original prompt from the response
        if original_prompt in generated_text:
            generated_text = generated_text.replace(original_prompt, "").strip()
        
        # Look for the response part
        lines = generated_text.split('\n')
        response_lines = []
        
        for line in lines:
            line = line.strip()
            if line and not line.startswith('Task:') and not line.startswith('User:'):
                response_lines.append(line)
            elif response_lines:  # Stop at next task/user prompt
                break
        
        if response_lines:
            return ' '.join(response_lines)
        
        return ""
    
    def _fallback_humanize(self, query_result: List[Dict[str, Any]], original_prompt: str) -> str:
        """Fallback humanization when API fails"""
        try:
            if not query_result:
                return "No projects found matching your criteria."
            
            # Check if it's a count query
            if len(query_result) == 1 and 'count' in query_result[0]:
                count = query_result[0]['count']
                technology = self._extract_technology_from_prompt(original_prompt)
                
                if technology:
                    return f"We have {count} project{'s' if count != 1 else ''} running on {technology}."
                else:
                    return f"We have {count} project{'s' if count != 1 else ''} in total."
            
            # For detailed results
            count = len(query_result)
            technology = self._extract_technology_from_prompt(original_prompt)
            
            if technology:
                response = f"We have {count} project{'s' if count != 1 else ''} running on {technology}:\n\n"
            else:
                response = f"We have {count} project{'s' if count != 1 else ''}:\n\n"
            
            for i, project in enumerate(query_result[:5], 1):  # Show max 5 projects
                response += f"{i}. {project.get('name', 'Unnamed Project')}\n"
                response += f"   Technology: {project.get('technology', 'Unknown')}\n"
                response += f"   Status: {project.get('status', 'Unknown')}\n"
                if project.get('description'):
                    response += f"   Description: {project.get('description')}\n"
                response += "\n"
            
            if count > 5:
                response += f"... and {count - 5} more projects."
            
            return response
            
        except Exception as e:
            print(f"Error in fallback humanization: {e}")
            return f"Found {len(query_result)} project{'s' if len(query_result) != 1 else ''} matching your criteria."
    
    def _extract_technology_from_prompt(self, prompt: str) -> str:
        """
        Extract technology name from the original prompt
        """
        prompt_lower = prompt.lower()
        
        if "react" in prompt_lower:
            return "React"
        elif "vue" in prompt_lower:
            return "Vue.js"
        elif "angular" in prompt_lower:
            return "Angular"
        elif "django" in prompt_lower:
            return "Django"
        elif "fastapi" in prompt_lower:
            return "FastAPI"
        
        return None
    
    def use_huggingface_api(self, prompt: str) -> str:
        """
        Alternative method using Hugging Face API (requires API key)
        """
        if not self.hf_api_key:
            return "Hugging Face API key not configured"
        
        headers = {"Authorization": f"Bearer {self.hf_api_key}"}
        
        payload = {
            "inputs": f"Translate this to SQL: {prompt}",
            "parameters": {
                "max_length": 100,
                "temperature": 0.7
            }
        }
        
        try:
            response = requests.post(self.hf_model_url, headers=headers, json=payload)
            response.raise_for_status()
            result = response.json()
            
            if isinstance(result, list) and len(result) > 0:
                return result[0].get('generated_text', 'SELECT * FROM projects')
            else:
                return 'SELECT * FROM projects'
                
        except Exception as e:
            print(f"Hugging Face API error: {e}")
            return 'SELECT * FROM projects'
