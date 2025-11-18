import React from 'react';
import TechProfileForm from './components/TechProfileForm';
import TechProfileView from './components/TechProfileView';
import './App.css';

function App() {
  const [view, setView] = React.useState<'form' | 'view'>('form');
  const [userId] = React.useState(1); // In production, this would come from auth

  const handleProfileCreated = () => {
    setView('view');
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>Tech Dating</h1>
        <p>Connect with tech professionals</p>
      </header>

      <main>
        <div className="view-toggle">
          <button onClick={() => setView('form')} className={view === 'form' ? 'active' : ''}>
            Create/Edit Profile
          </button>
          <button onClick={() => setView('view')} className={view === 'view' ? 'active' : ''}>
            View Profile
          </button>
        </div>

        {view === 'form' ? (
          <TechProfileForm userId={userId} onSuccess={handleProfileCreated} />
        ) : (
          <TechProfileView userId={userId} />
        )}
      </main>
    </div>
  );
}

export default App;
