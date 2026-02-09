import Quiz from "./components/Quiz";
import Chatbot from "./components/Chatbot"; // ✅ import chatbot

function App() {
  return (
    <div className="min-h-screen bg-gray-50">
      <h1 className="text-center text-2xl font-bold p-4">📘 AI Quiz Generator</h1>

      <div className="max-w-4xl mx-auto p-4 grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* ✅ Left: Quiz, Right: Chatbot */}
        <div className="bg-white rounded shadow p-4">
          <Quiz />
        </div>

        <div className="bg-white rounded shadow p-4">
          <Chatbot />
        </div>
      </div>
    </div>
  );
}

export default App;
