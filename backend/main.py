from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

app = FastAPI()

# Configuration CORS
origins = [
    "http://localhost:3000",
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Mock Data Generation ---
def generate_mock_data():
    projects = ['PROJ1', 'PROJ2', 'SUPPORT']
    developers = ['Alice', 'Bob', 'Charlie', 'David', 'Eve']
    issue_types = ['Story', 'Task', 'Bug']
    statuses = ['To Do', 'In Progress', 'Done']

    data = []
    end_date = datetime.now()
    start_date = end_date - timedelta(days=90)

    for i in range(500): # 500 tickets
        created_date = start_date + timedelta(seconds=np.random.randint(0, (end_date - start_date).total_seconds()))
        status = np.random.choice(statuses, p=[0.1, 0.2, 0.7])

        if status == 'Done':
            resolved_date = created_date + timedelta(days=np.random.randint(1, 10))
            if resolved_date > end_date:
                resolved_date = None
        else:
            resolved_date = None

        due_date = created_date + timedelta(days=np.random.randint(5, 20))

        data.append({
            'key': f'{np.random.choice(projects)}-{i+1}',
            'project': np.random.choice(projects),
            'assignee': np.random.choice(developers),
            'issue_type': np.random.choice(issue_types),
            'status': status,
            'story_points': np.random.choice([1, 2, 3, 5, 8, 13]),
            'created_at': created_date,
            'resolved_at': resolved_date,
            'due_date': due_date,
            'commits': np.random.randint(1, 10)
        })

    return pd.DataFrame(data)

def generate_performance_mock_data():
    projects = ['PROJ1', 'PROJ2', 'SUPPORT']
    users = ['Alice', 'Bob', 'Charlie', 'David', 'Eve']

    # Jira Comments
    comments_data = []
    for user in users:
        for project in projects:
            comments_data.append({'user': user, 'project': project, 'count': np.random.randint(5, 50)})

    # Jira Status Changes
    status_changes_data = []
    for user in users:
        for project in projects:
            status_changes_data.append({'user': user, 'project': project, 'count': np.random.randint(10, 80)})

    # GitLab Merge Requests
    merge_requests_data = []
    for user in users:
        merge_requests_data.append({'author': user, 'count': np.random.randint(2, 20)})

    return pd.DataFrame(comments_data), pd.DataFrame(status_changes_data), pd.DataFrame(merge_requests_data)

mock_df = generate_mock_data()
mock_df['created_at'] = pd.to_datetime(mock_df['created_at'])
mock_df['resolved_at'] = pd.to_datetime(mock_df['resolved_at'])

mock_comments_df, mock_status_changes_df, mock_merge_requests_df = generate_performance_mock_data()


# --- API Endpoints ---
@app.get("/")
def read_root():
    return {"message": "Jira Performance Dashboard API"}

@app.get("/api/tickets")
def get_tickets(project: str = None, assignee: str = None):
    df = mock_df.copy()
    if project:
        df = df[df['project'] == project]
    if assignee:
        df = df[df['assignee'] == assignee]
    return df.to_dict(orient='records')

@app.get("/api/metrics")
def get_metrics():
    created_per_day = mock_df.set_index('created_at').resample('D').size().reset_index(name='count')
    resolved_per_day = mock_df[mock_df['resolved_at'].notna()].set_index('resolved_at').resample('D').size().reset_index(name='count')
    return {
        'created_per_day': created_per_day.to_dict(orient='records'),
        'resolved_per_day': resolved_per_day.to_dict(orient='records'),
        'total_tickets': len(mock_df)
    }

@app.get("/api/forecast")
def get_forecast():
    resolved_weekly = mock_df[mock_df['resolved_at'].notna()].set_index('resolved_at').resample('W').size()
    if len(resolved_weekly) >= 4:
        last_4_weeks_avg = resolved_weekly.tail(4).mean()
        forecast = [round(last_4_weeks_avg) for _ in range(4)]
    else:
        forecast = [resolved_weekly.mean() for _ in range(4)] if not resolved_weekly.empty else [0,0,0,0]
    return {
        "next_4_weeks_velocity_forecast": forecast,
        "historical_weekly_throughput": resolved_weekly.reset_index(name='count').to_dict(orient='records')
    }

@app.get("/api/jira/comments")
def get_jira_comments(project: str = None, user: str = None):
    df = mock_comments_df.copy()
    if project:
        df = df[df['project'] == project]
    if user:
        df = df[df['user'] == user]

    df = df.groupby('user')['count'].sum().reset_index()
    return df.to_dict(orient='records')

@app.get("/api/jira/status-changes")
def get_jira_status_changes(project: str = None, user: str = None):
    df = mock_status_changes_df.copy()
    if project:
        df = df[df['project'] == project]
    if user:
        df = df[df['user'] == user]

    df = df.groupby('user')['count'].sum().reset_index()
    return df.to_dict(orient='records')

@app.get("/api/gitlab/merge-requests")
def get_gitlab_merge_requests(author: str = None):
    df = mock_merge_requests_df.copy()
    if author:
        df = df[df['author'] == author]

    df = df.groupby('author')['count'].sum().reset_index()
    return df.to_dict(orient='records')
