import { useEffect, useState } from "react";
import { getLatestEpds, startEpds, submitEpds } from "../api";

const EPDS_QUESTIONS = [
  "I have been able to laugh and see the funny side of things.",
  "I have looked forward with enjoyment to things.",
  "I have blamed myself unnecessarily when things went wrong.",
  "I have been anxious or worried for no good reason.",
  "I have felt scared or panicky for no very good reason.",
  "Things have been getting on top of me.",
  "I have been so unhappy that I have had difficulty sleeping.",
  "I have felt sad or miserable.",
  "I have been so unhappy that I have been crying.",
  "The thought of harming myself has occurred to me."
];

const EPDS_OPTIONS = [
  ["As much as I always could", "Not quite so much now", "Definitely not so much now", "Not at all"],
  ["As much as I ever did", "Rather less than I used to", "Definitely less than I used to", "Hardly at all"],
  ["No, never", "Not very often", "Yes, some of the time", "Yes, most of the time"],
  ["No, not at all", "Hardly ever", "Yes, sometimes", "Yes, very often"],
  ["No, not at all", "No, not much", "Yes, sometimes", "Yes, quite a lot"],
  ["No, I have been coping as well as ever", "No, most of the time I have coped quite well", "Yes, sometimes I haven't been coping as well as usual", "Yes, most of the time I haven't been able to cope at all"],
  ["No, not at all", "Not very often", "Yes, sometimes", "Yes, most of the time"],
  ["No, not at all", "Not very often", "Yes, quite often", "Yes, most of the time"],
  ["No, never", "Only occasionally", "Yes, quite often", "Yes, most of the time"],
  ["Never", "Hardly ever", "Sometimes", "Yes, quite often"]
];

export default function EpdsPanel({ userId, sessionId, language = "en" }) {
  const [loading, setLoading] = useState(true);
  const [latest, setLatest] = useState(null);
  const [showQuestionnaire, setShowQuestionnaire] = useState(false);
  const [answers, setAnswers] = useState(Array(10).fill(null));
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    loadLatestResult();
  }, [sessionId]);

  const loadLatestResult = async () => {
    if (!sessionId) {
      setLoading(false);
      return;
    }
    
    try {
      setLoading(true);
      const data = await getLatestEpds(sessionId);
      setLatest(data);
    } catch (err) {
      // 404 means no EPDS result yet - this is not an error
      const is404 = err.message?.includes('404') || err.message?.includes('Not Found');
      if (is404) {
        setLatest(null);
      } else {
        // Only log actual errors (network issues, 500s, etc.)
        console.error("EPDS load error", err);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleStartTest = () => {
    setAnswers(Array(10).fill(null));
    setShowQuestionnaire(true);
  };

  const handleAnswer = (questionIndex, optionIndex) => {
    const newAnswers = [...answers];
    newAnswers[questionIndex] = optionIndex;
    setAnswers(newAnswers);
  };

  const handleSubmit = async () => {
    if (answers.some(a => a === null)) {
      alert("Please answer all 10 questions before submitting.");
      return;
    }

    try {
      setSubmitting(true);
      const result = await submitEpds(answers, userId, sessionId, language);
      setLatest(result);
      setShowQuestionnaire(false);
      setAnswers(Array(10).fill(null));
    } catch (err) {
      console.error("EPDS submit error", err);
      alert("Failed to submit EPDS. Please try again.");
    } finally {
      setSubmitting(false);
    }
  };

  const formatDate = (timestamp) => {
    if (!timestamp) return "";
    const date = new Date(timestamp);
    const now = new Date();
    const diffDays = Math.floor((now - date) / (1000 * 60 * 60 * 24));
    
    if (diffDays === 0) return "Today";
    if (diffDays === 1) return "Yesterday";
    if (diffDays < 7) return `${diffDays} days ago`;
    return date.toLocaleDateString();
  };

  const getRiskLabel = (riskLevel) => {
    if (!riskLevel) return "Unknown";
    const level = riskLevel.toUpperCase();
    if (level.includes('LOW')) return "Minimal symptoms";
    if (level.includes('MODERATE')) return "Moderate symptoms";
    if (level.includes('HIGH')) return "Significant symptoms";
    return "Assessment complete";
  };

  const allAnswered = answers.every(a => a !== null);

  if (showQuestionnaire) {
    return (
      <div className="rounded-2xl bg-white p-6 shadow-sm border border-gray-100">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-neutral-900">EPDS Questionnaire</h2>
          <button
            onClick={() => setShowQuestionnaire(false)}
            className="text-sm text-gray-500 hover:text-gray-700"
          >
            Cancel
          </button>
        </div>
        
        <p className="text-sm text-gray-600 mb-6">
          Please answer how you have felt in the <strong>past 7 days</strong>.
        </p>

        <div className="space-y-6 max-h-[500px] overflow-y-auto pr-2">
          {EPDS_QUESTIONS.map((question, qIdx) => (
            <div key={qIdx} className="pb-4 border-b border-gray-100 last:border-0">
              <p className="text-sm font-medium text-neutral-900 mb-3">
                {qIdx + 1}. {question}
              </p>
              <div className="space-y-2">
                {EPDS_OPTIONS[qIdx].map((option, optIdx) => (
                  <button
                    key={optIdx}
                    onClick={() => handleAnswer(qIdx, optIdx)}
                    className={`w-full text-left px-4 py-2.5 rounded-lg border text-sm transition ${
                      answers[qIdx] === optIdx
                        ? "bg-[#ff6f7d] text-white border-[#ff6f7d]"
                        : "bg-white text-gray-700 border-gray-200 hover:border-[#ff6f7d] hover:bg-pink-50"
                    }`}
                  >
                    {option}
                  </button>
                ))}
              </div>
            </div>
          ))}
        </div>

        <div className="mt-6 pt-4 border-t border-gray-100">
          <button
            onClick={handleSubmit}
            disabled={!allAnswered || submitting}
            className={`w-full py-3 rounded-full text-sm font-medium transition ${
              allAnswered && !submitting
                ? "bg-[#ff6f7d] text-white hover:bg-[#ff5a6b]"
                : "bg-gray-200 text-gray-400 cursor-not-allowed"
            }`}
          >
            {submitting ? "Submitting..." : "Submit EPDS"}
          </button>
          {!allAnswered && (
            <p className="text-xs text-gray-500 text-center mt-2">
              {answers.filter(a => a !== null).length} / 10 questions answered
            </p>
          )}
        </div>
      </div>
    );
  }

  return (
    <div className="rounded-3xl bg-white text-neutral-800 p-6 shadow-sm border border-[#F3D9D0]">
      <h2 className="text-lg font-semibold mb-2">EPDS mood check</h2>

      {loading && <p className="text-sm text-neutral-600">Loading your latest result...</p>}

      {!loading && !latest && (
        <>
          <p className="mb-4 text-sm text-neutral-600 leading-relaxed">
            No EPDS result yet. You can take the mood check to see your current score.
          </p>
          <button
            onClick={handleStartTest}
            className="px-5 py-2.5 rounded-full bg-[#FF6F7D] text-white text-sm font-medium hover:bg-[#ff5a6b] transition shadow-sm"
          >
            Start EPDS check
          </button>
        </>
      )}

      {!loading && latest && (
        <>
          <div className="mb-4">
            <p className="text-sm mb-1 text-neutral-700">
              Last score: <span className="font-bold text-xl">{latest.total_score}</span>
              <span className="text-neutral-500"> / 30</span>
            </p>
            <p className="text-sm text-neutral-600 mb-1">
              {getRiskLabel(latest.risk_level)}
            </p>
            <p className="text-xs text-neutral-500">
              Taken {formatDate(latest.timestamp)}
            </p>
          </div>
          
          {latest.feedback_message && (
            <p className="text-sm text-neutral-700 mb-4 p-3 bg-[#FFF7F2] rounded-lg border border-[#F3D9D0]">
              {latest.feedback_message}
            </p>
          )}
          
          <button
            onClick={handleStartTest}
            className="px-5 py-2.5 rounded-full bg-[#FF6F7D] text-white text-sm font-medium hover:bg-[#ff5a6b] transition shadow-sm"
          >
            Retake EPDS check
          </button>
        </>
      )}
    </div>
  );
}
