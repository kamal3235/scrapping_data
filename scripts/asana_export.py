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
    """Export task GIDs from Asana project"""
    
    try:
        # Create API instance
        tasks_api = asana.TasksApi(api_client)
        
        print(f"Fetching tasks from project {PROJECT_ID}...")
        
        # Get all tasks with basic fields
        all_tasks = list(tasks_api.get_tasks_for_project(PROJECT_ID, {
            'opt_fields': ['gid', 'name', 'completed', 'created_at', 'modified_at']
        }))
        
        print(f"Found {len(all_tasks)} total tasks in project")
        
        # Extract GID data
        gid_data = []
        for i, task in enumerate(all_tasks, 1):
            gid_data.append({
                'task_number': i,
                'gid': task.get('gid', ''),
                'name': task.get('name', 'Unknown'),
                'completed': task.get('completed', False),
                'created_at': task.get('created_at', ''),
                'modified_at': task.get('modified_at', '')
            })
            
            # Show progress for first 10 tasks
            if i <= 10:
                print(f"Task {i}: {task.get('name', 'Unknown')} (GID: {task.get('gid', 'N/A')})")
        
        # Create DataFrame
        df = pd.DataFrame(gid_data)
        
        # Save to CSV
        output_file = "data/task_gids.csv"
        df.to_csv(output_file, index=False)
        
        print(f"\n✅ Successfully exported {len(gid_data)} task GIDs")
        print(f"✅ Saved to: {output_file}")
        print(f"✅ DataFrame shape: {df.shape}")
        
        # Show sample data
        print(f"\n=== SAMPLE DATA (First 5 tasks) ===")
        print(df.head().to_string(index=False))
        
        return df
        
    except ApiException as e:
        print(f"❌ Asana API Error: {e}")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

if __name__ == "__main__":
    print("=== Asana Task GID Exporter ===")
    print(f"Project ID: {PROJECT_ID}")
    print()
    
    df = main()
    
    if df is not None:
        print(f"\n🎉 Export completed successfully!")
    else:
        print(f"\n💥 Export failed. Please check your configuration.")