import asana
import pandas as pd
import os
from asana.rest import ApiException
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# 🔹 Use your Asana Personal Access Token
ASANA_PAT = os.getenv("ASANA_PAT")

# 🔹 Project ID where tasks are stored
PROJECT_ID = os.getenv("PROJECT_ID", "1206601659692567")

# Configure the Asana client
configuration = asana.Configuration()
configuration.access_token = ASANA_PAT
api_client = asana.ApiClient(configuration)

def main():
    """Export only tasks with 'Done' status from Asana project"""
    
    try:
        # Create API instance
        tasks_api = asana.TasksApi(api_client)
        
        print(f"Fetching tasks from project {PROJECT_ID}...")
        print("Looking for tasks with 'Done' custom field...")
        
        # Get all tasks with custom fields
        all_tasks = list(tasks_api.get_tasks_for_project(PROJECT_ID, {
            'opt_fields': ['gid', 'name', 'completed', 'custom_fields']
        }))
        
        print(f"Found {len(all_tasks)} total tasks in project")
        
        # Filter for tasks with "Done" custom field
        done_tasks = []
        
        for i, task in enumerate(all_tasks, 1):
            print(f"Checking task {i}: {task.get('name', 'Unknown')}")
            
            # Check if task has custom fields
            if 'custom_fields' in task and task['custom_fields']:
                print(f"  Custom fields found: {len(task['custom_fields'])}")
                
                is_done = False
                done_field_name = ""
                done_field_value = ""
                
                for field in task['custom_fields']:
                    field_name = field.get('name', '')
                    field_value = field.get('text_value', '') or field.get('display_value', '') or field.get('enum_value', {}).get('name', '')
                    field_type = field.get('type', '')
                    
                    print(f"    {field_name} ({field_type}): {field_value}")
                    
                    # Check if this field indicates "Done" status
                    if ('done' in field_name.lower() or 'status' in field_name.lower()) and 'done' in str(field_value).lower():
                        is_done = True
                        done_field_name = field_name
                        done_field_value = field_value
                        print(f"    ✅ FOUND DONE TASK!")
                        break
                
                if is_done:
                    done_tasks.append({
                        'task_number': len(done_tasks) + 1,
                        'gid': task.get('gid', ''),
                        'name': task.get('name', 'Unknown'),
                        'completed': task.get('completed', False),
                        'done_field_name': done_field_name,
                        'done_field_value': done_field_value,
                        'total_custom_fields': len(task['custom_fields'])
                    })
            else:
                print("  No custom fields found")
        
        print(f"\nFound {len(done_tasks)} tasks with 'Done' status")
        
        if done_tasks:
            # Create DataFrame
            df = pd.DataFrame(done_tasks)
            
            # Save to CSV
            output_file = "data/done_tasks.csv"
            df.to_csv(output_file, index=False)
            
            print(f"✅ Successfully exported {len(done_tasks)} Done tasks")
            print(f"✅ Saved to: {output_file}")
            print(f"✅ DataFrame shape: {df.shape}")
            
            # Show sample data
            print(f"\n=== DONE TASKS FOUND ===")
            for i, task in enumerate(done_tasks[:5], 1):
                print(f"Task {i}:")
                print(f"  GID: {task['gid']}")
                print(f"  Name: {task['name']}")
                print(f"  Done Field: {task['done_field_name']} = {task['done_field_value']}")
                print(f"  Completed: {task['completed']}")
                print()
            
            if len(done_tasks) > 5:
                print(f"... and {len(done_tasks) - 5} more Done tasks")
        else:
            print("❌ No tasks with 'Done' status found")
            print("\nThis could mean:")
            print("- No custom fields are accessible via API")
            print("- 'Done' field has a different name")
            print("- Tasks use different status values")
            print("- API permissions don't include custom fields")
        
        return df if done_tasks else None
        
    except ApiException as e:
        print(f"❌ Asana API Error: {e}")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

if __name__ == "__main__":
    print("=== Asana Done Tasks Exporter ===")
    print(f"Project ID: {PROJECT_ID}")
    print()
    
    df = main()
    
    if df is not None:
        print(f"\n🎉 Export completed successfully!")
    else:
        print(f"\n💥 Export failed or no Done tasks found.")
