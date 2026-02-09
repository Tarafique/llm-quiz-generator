import { useEffect, useState } from 'react';

export default function Quiz() {
  const [questions, setQuestions] = useState([]);
  const [filtered, setFiltered] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [difficulties, setDifficulties] = useState([]);
  const [subjectFilter, setSubjectFilter] = useState("All");
  const [difficultyFilter, setDifficultyFilter] = useState("All");

  const [currentIndex, setCurrentIndex] = useState(0);
  const [selectedOptions, setSelectedOptions] = useState({});
  const [submitted, setSubmitted] = useState({});
  const [explanations, setExplanations] = useState({});
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetch('http://127.0.0.1:8000/mcqs')
      .then((res) => res.json())
      .then((data) => {
        setQuestions(data);
        setFiltered(data);
        setSubjects(["All", ...new Set(data.map(q => q.subject))]);
        setDifficulties(["All", ...new Set(data.map(q => q.difficulty))]);
      });
  }, []);

  useEffect(() => {
    let result = [...questions];
    if (subjectFilter !== "All") {
      result = result.filter(q => q.subject === subjectFilter);
    }
    if (difficultyFilter !== "All") {
      result = result.filter(q => q.difficulty === difficultyFilter);
    }
    setFiltered(result);
    setCurrentIndex(0);
  }, [subjectFilter, difficultyFilter, questions]);

  if (!filtered.length) return <div className="p-6 text-center text-xl">🔄 Loading or no questions found</div>;

  const current = filtered[currentIndex];
  const selected = selectedOptions[current.id];
  const explanation = explanations[current.id];
  const isSubmitted = submitted[current.id];

  const handleSelect = (key) => {
    if (isSubmitted) return;
    setSelectedOptions(prev => ({ ...prev, [current.id]: key }));
  };

  const handleSubmit = () => {
    if (!selected) return;
    setSubmitted(prev => ({ ...prev, [current.id]: true }));
  };

  const handleExplain = async () => {
    if (!selected || !isSubmitted) return;
    setLoading(true);
    try {
      const res = await fetch("http://127.0.0.1:8000/generate-explanation", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question: current.question,
          correct_option: current.correct_option
        })
      });
      const data = await res.json();
      setExplanations(prev => ({ ...prev, [current.id]: data.explanation }));
    } catch (e) {
      console.error("Explanation error:", e);
    }
    setLoading(false);
  };

  const getOptionClass = (key) => {
    if (!isSubmitted) return selected === key ? "bg-blue-100 border-blue-500" : "hover:bg-gray-100";
    if (key === current.correct_option) return "bg-green-500 text-white";
    if (selected === key) return "bg-red-500 text-white";
    return "bg-gray-100";
  };

  return (
    <div className="p-6 max-w-xl mx-auto bg-white rounded-xl shadow-md space-y-4">
      {/* Filters */}
      <div className="flex gap-4">
        <select
          className="px-2 py-1 border rounded"
          value={subjectFilter}
          onChange={e => setSubjectFilter(e.target.value)}
        >
          {subjects.map(sub => (
            <option key={sub} value={sub}>{sub}</option>
          ))}
        </select>
        <select
          className="px-2 py-1 border rounded"
          value={difficultyFilter}
          onChange={e => setDifficultyFilter(e.target.value)}
        >
          {difficulties.map(level => (
            <option key={level} value={level}>{level}</option>
          ))}
        </select>
      </div>

      {/* Question */}
      <h2 className="text-xl font-bold">{`Q${currentIndex + 1}: ${current.question}`}</h2>
      <ul className="space-y-2">
        {Object.entries(current.options).map(([key, val]) => (
          <li
            key={key}
            onClick={() => handleSelect(key)}
            className={`cursor-pointer px-4 py-2 rounded border transition ${getOptionClass(key)}`}
          >
            <strong>{key}.</strong> {val}
          </li>
        ))}
      </ul>

      {/* Navigation */}
      <div className="flex justify-between pt-4">
        <button
          onClick={() => setCurrentIndex(i => Math.max(i - 1, 0))}
          disabled={currentIndex === 0}
          className="px-4 py-2 bg-gray-200 rounded hover:bg-gray-300 disabled:opacity-50"
        >⬅ Previous</button>

        <button
          onClick={() => setCurrentIndex(i => Math.min(i + 1, filtered.length - 1))}
          disabled={currentIndex === filtered.length - 1}
          className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 disabled:opacity-50"
        >Next ➡</button>
      </div>

      {/* Submit & Explain */}
      <div className="flex justify-center gap-4 pt-4">
        <button
          onClick={handleSubmit}
          disabled={!selected || isSubmitted}
          className="px-4 py-2 bg-green-500 text-white rounded hover:bg-green-600 disabled:opacity-50"
        >
          {isSubmitted ? "Submitted" : "Submit"}
        </button>

        <button
          onClick={handleExplain}
          disabled={!selected || !isSubmitted || loading}
          className="px-4 py-2 bg-purple-500 text-white rounded hover:bg-purple-600 disabled:opacity-50"
        >
          {loading ? "Explaining..." : "Explain"}
        </button>
      </div>

      {/* Explanation */}
      {explanation && (
        <div className="mt-6 bg-gray-100 p-4 rounded border">
          <strong>Explanation:</strong>
          <p className="mt-2 whitespace-pre-line">{explanation}</p>
        </div>
      )}
    </div>
  );
}
