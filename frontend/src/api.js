import axios from 'axios';

// Get current host dynamically to support remote environments
const host = window.location.hostname;
export const api = axios.create({
    baseURL: `http://${host}:8000/api/v1`
});