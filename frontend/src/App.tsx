import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import { RegisterForm } from './components/RegisterForm';
import MatchAnalyticsDashboard from './components/MatchAnalyticsDashboard';
import './App.css';
import './components/MatchAnalyticsDashboard.css';

function App() {
  return (
    <Router>
      <div className="app">
        <nav className="app-nav">
          <Link to="/">Home</Link>
          <Link to="/register">Register</Link>
          <Link to="/analytics">Analytics</Link>
        </nav>

        <Routes>
          <Route path="/" element={
            <div className="home-page">
              <h1>Welcome to Tech Dating</h1>
              <p>Connect with tech professionals who share your interests.</p>
            </div>
          } />
          <Route path="/register" element={<RegisterForm />} />
          <Route path="/analytics" element={<MatchAnalyticsDashboard />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
