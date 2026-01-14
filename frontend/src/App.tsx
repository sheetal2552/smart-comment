import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Header } from './components/layout';
import PostList from './pages/PostList';
import PostDetail from './pages/PostDetail';
import Moderator from './pages/Moderator';
import { Toaster } from 'react-hot-toast';
import './App.css';

function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 via-blue-50/30 to-purple-50/20 dark:from-gray-900 dark:via-gray-900 dark:to-gray-900">
      <Toaster 
        position="top-right" 
        toastOptions={{
          className: 'bg-white dark:bg-gray-800 text-gray-900 dark:text-white shadow-lg',
          duration: 4000,
        }} 
      />
      
      <Router>
        <Header />
        <div className="container mx-auto px-4 py-8">
          <main>
            <Routes>
              <Route path="/" element={<PostList />} />
              <Route path="/posts/:id" element={<PostDetail />} />
              <Route path="/moderator" element={<Moderator />} />
            </Routes>
          </main>
        </div>
      </Router>
    </div>
  );
}

export default App;
