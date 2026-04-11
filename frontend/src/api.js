import axios from 'axios';

// Since we configured Vite proxy in vite.config.js, we can just use relative paths.
// The proxy will forward any requests starting with '/api' to 'http://127.0.0.1:8000'
export const api = axios.create({
    baseURL: '/api/v1'
});