import { useEffect, useState } from 'react';
import axios from 'axios';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend } from 'recharts';

const API_BASE_URL = 'http://localhost:8000/api';

const ChartContainer = ({ title, children }) => (
    <div className="bg-white shadow-lg rounded-lg p-6 mt-8">
        <h3 className="text-xl font-semibold text-gray-800 mb-4">{title}</h3>
        {children}
    </div>
);

function PAPIndicators() {
    const [commentData, setCommentData] = useState([]);
    const [statusChangeData, setStatusChangeData] = useState([]);
    const [mergeRequestData, setMergeRequestData] = useState([]);

    const [projects, setProjects] = useState([]);
    const [users, setUsers] = useState([]);

    const [selectedProject, setSelectedProject] = useState('');
    const [selectedUser, setSelectedUser] = useState('');

    useEffect(() => {
        // Fetch projects and users for filters
        axios.get(`${API_BASE_URL}/tickets`)
            .then(response => {
                const tickets = response.data;
                const uniqueProjects = [...new Set(tickets.map(t => t.project))];
                const uniqueUsers = [...new Set(tickets.map(t => t.assignee))];
                setProjects(uniqueProjects);
                setUsers(uniqueUsers);
            })
            .catch(error => console.error('Error fetching filter data:', error));
    }, []);

    useEffect(() => {
        const fetchChartData = () => {
            const params = {
                project: selectedProject,
                user: selectedUser
            };

            axios.get(`${API_BASE_URL}/jira/comments`, { params })
                .then(response => setCommentData(response.data))
                .catch(error => console.error('Error fetching comment data:', error));

            axios.get(`${API_BASE_URL}/jira/status-changes`, { params })
                .then(response => setStatusChangeData(response.data))
                .catch(error => console.error('Error fetching status change data:', error));

            axios.get(`${API_BASE_URL}/gitlab/merge-requests`, { params: { author: selectedUser } })
                .then(response => setMergeRequestData(response.data))
                .catch(error => console.error('Error fetching merge request data:', error));
        };

        fetchChartData();
    }, [selectedProject, selectedUser]);

    return (
        <div className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
            <div className="flex space-x-4 mb-4">
                <select onChange={(e) => setSelectedProject(e.target.value)} value={selectedProject} className="p-2 border rounded">
                    <option value="">All Projects</option>
                    {projects.map(p => <option key={p} value={p}>{p}</option>)}
                </select>
                <select onChange={(e) => setSelectedUser(e.target.value)} value={selectedUser} className="p-2 border rounded">
                    <option value="">All Users</option>
                    {users.map(u => <option key={u} value={u}>{u}</option>)}
                </select>
            </div>

            <ChartContainer title="Jira Ticket Comments by User">
                <BarChart width={600} height={300} data={commentData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="user" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="count" fill="#8884d8" name="Comments" />
                </BarChart>
            </ChartContainer>

            <ChartContainer title="Jira Ticket Status Changes by User">
                <BarChart width={600} height={300} data={statusChangeData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="user" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="count" fill="#82ca9d" name="Status Changes" />
                </BarChart>
            </ChartContainer>

            <ChartContainer title="GitLab Merge Requests by Author">
                <BarChart width={600} height={300} data={mergeRequestData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="author" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="count" fill="#ffc658" name="Merge Requests" />
                </BarChart>
            </ChartContainer>
        </div>
    );
}

export default PAPIndicators;
