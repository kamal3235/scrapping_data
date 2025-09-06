import asana
import pandas as pd
import os
from asana.rest import ApiException
from dotenv import load_dotenv
import json

# Load environment variables from .env file
load_dotenv()

# 🔹 Use your Asana Personal Access Token
ASANA_PAT = os.getenv("ASANA_PAT")
PROJECT_ID = os.getenv("PROJECT_ID", "1206601659692567")

# Configure the Asana client
configuration = asana.Configuration()
configuration.access_token = ASANA_PAT
api_client = asana.ApiClient(configuration)

def get_basic_task_info(tasks_api, gid):
    """Get basic task information that we can actually access"""
    try:
        print(f"Fetching basic info for GID: {gid}")
        
        # Try different field combinations to see what works
        field_combinations = [
            ['gid', 'name'],
            ['gid', 'name', 'completed'],
            ['gid', 'name', 'completed', 'created_at'],
            ['gid', 'name', 'completed', 'created_at', 'modified_at'],
            ['gid', 'name', 'completed', 'created_at', 'modified_at', 'notes'],
            ['gid', 'name', 'completed', 'created_at', 'modified_at', 'notes', 'description'],
            ['gid', 'name', 'completed', 'created_at', 'modified_at', 'notes', 'description', 'custom_fields']
        ]
        
        task_data = {'gid': gid}
        
        for fields in field_combinations:
            try:
                print(f"  Trying fields: {fields}")
                task = tasks_api.get_task(gid, {'opt_fields': fields})
                
                print(f"  ✅ Success! Available keys: {list(task.keys())}")
                
                # Extract available data
                task_data.update({
                    'name': task.get('name', ''),
                    'completed': task.get('completed', False),
                    'created_at': task.get('created_at', ''),
                    'modified_at': task.get('modified_at', ''),
                    'notes': task.get('notes', ''),
                    'description': task.get('description', ''),
                    'html_notes': task.get('html_notes', ''),
                    'assignee': task.get('assignee', {}).get('name', '') if task.get('assignee') else '',
                    'due_on': task.get('due_on', ''),
                    'permalink_url': task.get('permalink_url', ''),
                    'workspace': task.get('workspace', {}).get('name', '') if task.get('workspace') else ''
                })
                
                # Try to get custom fields
                if 'custom_fields' in task and task['custom_fields']:
                    print(f"  Found {len(task['custom_fields'])} custom fields")
                    custom_fields = {}
                    for field in task['custom_fields']:
                        field_name = field.get('name', '')
                        field_type = field.get('type', '')
                        field_value = field.get('text_value', '') or field.get('display_value', '') or field.get('number_value', '')
                        custom_fields[field_name] = {
                            'type': field_type,
                            'value': field_value
                        }
                        print(f"    {field_name} ({field_type}): {field_value}")
                    
                    task_data['custom_fields'] = json.dumps(custom_fields)
                else:
                    task_data['custom_fields'] = '{}'
                
                # If we got name, we're good
                if task.get('name'):
                    print(f"  ✅ Got task name: {task.get('name')}")
                    break
                else:
                    print(f"  ⚠️ No name found, trying next combination...")
                    
            except Exception as e:
                print(f"  ❌ Failed with fields {fields}: {e}")
                continue
        
        return task_data
        
    except Exception as e:
        print(f"❌ Error getting basic info for {gid}: {e}")
        return {'gid': gid, 'error': str(e)}

def get_stories_info(stories_api, gid):
    """Get stories (comments, changes) for a task"""
    try:
        print(f"  Fetching stories for GID: {gid}")
        
        stories_generator = stories_api.get_stories_for_task(gid, {
            'opt_fields': ['gid', 'type', 'text', 'created_at', 'created_by']
        })
        
        stories = list(stories_generator)
        print(f"  Found {len(stories)} stories")
        
        story_data = []
        for story in stories:
            story_info = {
                'gid': story.get('gid', ''),
                'type': story.get('type', ''),
                'text': story.get('text', ''),
                'created_at': story.get('created_at', ''),
                'created_by': story.get('created_by', {}).get('name', 'Unknown') if story.get('created_by') else 'Unknown'
            }
            story_data.append(story_info)
        
        return story_data
        
    except Exception as e:
        print(f"  ❌ Error fetching stories: {e}")
        return []

def main():
    """Main function to scrape basic task data"""
    print("=== Asana Basic Task Scraper ===")
    print(f"Project ID: {PROJECT_ID}")
    print()
    
    try:
        # Create API instances
        tasks_api = asana.TasksApi(api_client)
        stories_api = asana.StoriesApi(api_client)
        
        # Read GIDs from our previous export
        try:
            gid_df = pd.read_csv("data/task_gids.csv")
            gids = gid_df['gid'].tolist()[:5]  # Test with first 5 GIDs
            print(f"Found {len(gids)} GIDs to process")
        except FileNotFoundError:
            print("❌ task_gids.csv not found. Please run asana_export.py first.")
            return
        
        # Process each GID
        detailed_data = []
        
        for i, gid in enumerate(gids, 1):
            print(f"\n--- Processing {i}/{len(gids)} ---")
            
            # Get basic task info
            task_data = get_basic_task_info(tasks_api, gid)
            
            # Get stories info
            stories = get_stories_info(stories_api, gid)
            task_data['stories'] = json.dumps(stories)
            task_data['total_stories'] = len(stories)
            
            detailed_data.append(task_data)
            print(f"✅ Successfully processed GID: {gid}")
        
        # Save detailed data
        if detailed_data:
            df = pd.DataFrame(detailed_data)
            output_file = "data/basic_task_data.csv"
            df.to_csv(output_file, index=False)
            
            print(f"\n✅ Successfully processed {len(detailed_data)} tasks")
            print(f"✅ Saved to: {output_file}")
            print(f"✅ DataFrame shape: {df.shape}")
            
            # Show sample data
            print(f"\n=== SAMPLE DATA ===")
            print(f"Columns: {list(df.columns)}")
            
            # Show first task details
            if len(detailed_data) > 0:
                first_task = detailed_data[0]
                print(f"\nFirst task details:")
                for key, value in first_task.items():
                    if key not in ['stories', 'custom_fields'] and isinstance(value, str) and len(value) > 100:
                        print(f"  {key}: {value[:100]}...")
                    else:
                        print(f"  {key}: {value}")
        else:
            print("❌ No data collected")
    
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
