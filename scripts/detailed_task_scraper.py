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

def get_detailed_task_data(tasks_api, stories_api, gid):
    """Get detailed data for a specific task GID"""
    try:
        print(f"Fetching detailed data for GID: {gid}")
        
        # Get comprehensive task details
        task = tasks_api.get_task(gid, {
            'opt_fields': [
                'gid', 'name', 'notes', 'html_notes', 'description', 'completed',
                'custom_fields', 'custom_fields.name', 'custom_fields.text_value', 
                'custom_fields.type', 'custom_fields.enum_value', 'custom_fields.display_value',
                'custom_fields.number_value', 'custom_fields.date_value',
                'memberships', 'projects', 'assignee', 'due_on', 'created_at', 'modified_at',
                'tags', 'followers', 'parent', 'workspace', 'permalink_url',
                'dependencies', 'dependents', 'subtasks', 'stories'
            ]
        })
        
        print(f"✅ Task loaded: {task.get('name', 'Unknown')}")
        print(f"  Available keys: {list(task.keys())}")
        
        # Extract basic info
        task_data = {
            'gid': gid,
            'name': task.get('name', ''),
            'description': task.get('description', ''),
            'notes': task.get('notes', ''),
            'html_notes': task.get('html_notes', ''),
            'completed': task.get('completed', False),
            'created_at': task.get('created_at', ''),
            'modified_at': task.get('modified_at', ''),
            'permalink_url': task.get('permalink_url', ''),
            'assignee': task.get('assignee', {}).get('name', '') if task.get('assignee') else '',
            'due_on': task.get('due_on', ''),
            'workspace': task.get('workspace', {}).get('name', '') if task.get('workspace') else ''
        }
        
        # Extract custom fields
        custom_fields = {}
        if 'custom_fields' in task and task['custom_fields']:
            print(f"  Found {len(task['custom_fields'])} custom fields:")
            for field in task['custom_fields']:
                field_name = field.get('name', '')
                field_type = field.get('type', '')
                
                # Get value based on field type
                if field_type == 'text':
                    field_value = field.get('text_value', '')
                elif field_type == 'number':
                    field_value = field.get('number_value', '')
                elif field_type == 'enum':
                    enum_value = field.get('enum_value', {})
                    field_value = enum_value.get('name', '') if enum_value else ''
                elif field_type == 'date':
                    field_value = field.get('date_value', '')
                else:
                    field_value = field.get('display_value', '') or field.get('text_value', '')
                
                custom_fields[field_name] = {
                    'type': field_type,
                    'value': field_value
                }
                
                print(f"    {field_name} ({field_type}): {field_value}")
        
        task_data['custom_fields'] = json.dumps(custom_fields)
        
        # Get stories (comments, status changes, etc.)
        try:
            stories_generator = stories_api.get_stories_for_task(gid, {
                'opt_fields': ['gid', 'type', 'text', 'created_at', 'created_by', 'resource_subtype']
            })
            
            # Convert generator to list
            stories = list(stories_generator)
            
            comments = []
            status_changes = []
            other_stories = []
            
            for story in stories:
                story_type = story.get('type', '')
                story_subtype = story.get('resource_subtype', '')
                story_text = story.get('text', '')
                created_by = story.get('created_by', {}).get('name', 'Unknown')
                created_at = story.get('created_at', '')
                
                story_data = {
                    'type': story_type,
                    'subtype': story_subtype,
                    'text': story_text,
                    'created_by': created_by,
                    'created_at': created_at
                }
                
                if story_type == 'comment':
                    comments.append(story_data)
                elif story_type == 'status_change':
                    status_changes.append(story_data)
                else:
                    other_stories.append(story_data)
            
            task_data['comments'] = json.dumps(comments)
            task_data['status_changes'] = json.dumps(status_changes)
            task_data['other_stories'] = json.dumps(other_stories)
            task_data['total_comments'] = len(comments)
            task_data['total_stories'] = len(stories)
            
            print(f"  Found {len(comments)} comments, {len(status_changes)} status changes, {len(other_stories)} other stories")
            
        except Exception as e:
            print(f"  Error fetching stories: {e}")
            task_data['comments'] = '[]'
            task_data['status_changes'] = '[]'
            task_data['other_stories'] = '[]'
            task_data['total_comments'] = 0
            task_data['total_stories'] = 0
        
        # Get subtasks
        try:
            subtasks_generator = tasks_api.get_subtasks_for_task(gid, {
                'opt_fields': ['gid', 'name', 'completed']
            })
            
            # Convert generator to list
            subtasks = list(subtasks_generator)
            
            subtask_data = []
            for subtask in subtasks:
                subtask_data.append({
                    'gid': subtask.get('gid', ''),
                    'name': subtask.get('name', ''),
                    'completed': subtask.get('completed', False)
                })
            
            task_data['subtasks'] = json.dumps(subtask_data)
            task_data['total_subtasks'] = len(subtasks)
            print(f"  Found {len(subtasks)} subtasks")
            
        except Exception as e:
            print(f"  Error fetching subtasks: {e}")
            task_data['subtasks'] = '[]'
            task_data['total_subtasks'] = 0
        
        return task_data
        
    except Exception as e:
        print(f"❌ Error getting detailed data for {gid}: {e}")
        return None

def main():
    """Main function to scrape detailed task data"""
    print("=== Asana Detailed Task Scraper ===")
    print(f"Project ID: {PROJECT_ID}")
    print()
    
    try:
        # Create API instances
        tasks_api = asana.TasksApi(api_client)
        stories_api = asana.StoriesApi(api_client)
        
        # Read GIDs from our previous export
        try:
            gid_df = pd.read_csv("data/task_gids.csv")
            gids = gid_df['gid'].tolist()[:10]  # Test with first 10 GIDs
            print(f"Found {len(gids)} GIDs to process")
        except FileNotFoundError:
            print("❌ task_gids.csv not found. Please run asana_export.py first.")
            return
        
        # Process each GID
        detailed_data = []
        
        for i, gid in enumerate(gids, 1):
            print(f"\n--- Processing {i}/{len(gids)} ---")
            
            task_data = get_detailed_task_data(tasks_api, stories_api, gid)
            
            if task_data:
                detailed_data.append(task_data)
                print(f"✅ Successfully processed GID: {gid}")
            else:
                print(f"❌ Failed to process GID: {gid}")
        
        # Save detailed data
        if detailed_data:
            df = pd.DataFrame(detailed_data)
            output_file = "data/detailed_task_data.csv"
            df.to_csv(output_file, index=False)
            
            print(f"\n✅ Successfully processed {len(detailed_data)} tasks")
            print(f"✅ Saved to: {output_file}")
            print(f"✅ DataFrame shape: {df.shape}")
            
            # Show sample data
            print(f"\n=== SAMPLE DATA ===")
            print(f"Columns: {list(df.columns)}")
            
            # Show custom fields for first task
            if len(detailed_data) > 0:
                first_task = detailed_data[0]
                print(f"\nFirst task custom fields:")
                try:
                    custom_fields = json.loads(first_task['custom_fields'])
                    for field_name, field_data in custom_fields.items():
                        print(f"  {field_name}: {field_data['value']} ({field_data['type']})")
                except:
                    print("  No custom fields found")
        else:
            print("❌ No detailed data collected")
    
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
