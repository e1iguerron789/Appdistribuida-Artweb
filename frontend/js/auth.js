export const auth = {
    saveToken(token) {
        localStorage.setItem('access_token', token);
    },
    getToken() {
        return localStorage.getItem('access_token');
    },
    logout() {
        localStorage.removeItem('access_token');
        window.location.href = '/login.html';
    }
};