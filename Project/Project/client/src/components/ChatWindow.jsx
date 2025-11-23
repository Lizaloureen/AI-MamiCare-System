/**
 * ChatWindow Component - Turn-by-Turn Conversation Handler
 * 
 * KEY ARCHITECTURE PRINCIPLES:
 * 
 * 1. CONVERSATION HISTORY:
 *    - Frontend maintains LOCAL message history for UI display ONLY
 *    - Backend maintains AUTHORITATIVE conversation history in MongoDB
 *    - Each request sends ONLY the latest user message (not concatenated history)
 * 
 * 2. REQUEST FORMAT:
 *    POST /api/chat/ask
 *    {
 *      "message": "latest user input only",     // Current message ONLY
 *      "user_id": "user123",
 *      "language": "en" | "sw" | "ki",          // Current language
 *      "session_id": "session_abc"              // Backend uses this to load history
 *    }
 * 
 * 3. BACKEND RESPONSIBILITIES:
 *    - Loads conversation history from MongoDB using session_id
 *    - Applies conversation context for turn-by-turn flow
 *    - Returns response in requested language
 *    - Applies risk-aware logic (HIGH_RISK skips history)
 * 
 * 4. RISK DISPLAY:
 *    - Risk levels shown as badges (LOW/MODERATE/HIGH)
 *    - HIGH_RISK triggers crisis support banner
 *    - Never modify backend response text
 * 
 * 5. MULTILINGUAL SUPPORT:
 *    - Language selector controls response language
 *    - Each message sent with current language setting
 *    - UI text (placeholders, errors) adapts to language
 */

import { useEffect, useMemo, useRef, useState } from "react";
import { sendChatMessage, sendChatMessageV2, startEpds, submitEpds, fetchChatSession } from "../api";
import { UI_COPY } from "../constants/uiCopy";
import LanguageToggle from "./LanguageToggle";

const makeId = () =>
  typeof crypto !== "undefined" && crypto.randomUUID
    ? crypto.randomUUID()
    : Math.random().toString(36).slice(2);

const createBotMessage = (
  text,
  riskLevel = null,
  sources = [],
  escalation = false,
  analysis = null,
  showRiskBadge = false,
  showDisclaimer = false,
  disclaimerText = null,
  contextCategory = null,
  responseTimeMs = null,
  urgencyLevel = null,
  urgencyGuidance = null,
  followUpQuestion = null,
) => ({
  id: makeId(),
  sender: "bot",
  text,
  riskLevel,
  sources,
  escalation,
  analysis,
  showRiskBadge,
  showDisclaimer,
  disclaimerText,
  contextCategory,
  responseTimeMs,
  urgencyLevel,
  urgencyGuidance,
  followUpQuestion,
});

function MessageBubble({ sender, text, riskLevel, sources = [], escalation, showRiskBadge, urgencyLevel, urgencyGuidance, followUpQuestion, onFollowUpClick }) {
  const isUser = sender === "user";

  return (
    <div className={`flex w-full ${isUser ? "justify-end" : "justify-start"}`}>
      <div className={`max-w-[80%] px-4 py-2 text-sm leading-relaxed ${
        isUser 
          ? "rounded-3xl bg-[#FF7A70] text-white" 
          : "rounded-3xl bg-white text-neutral-900 shadow-[0_1px_3px_rgba(0,0,0,0.06)]"
      }`}>
        {/* Display ONLY what backend returns - no modification */}
        <p className="m-0 whitespace-pre-wrap">{text}</p>
        
        {/* Urgency Alert - URGENT/SOON/MONITOR */}
        {!isUser && urgencyLevel && urgencyLevel !== "NONE" && urgencyGuidance && (
          <div className={`mt-3 p-3 rounded-lg border-l-4 ${
            urgencyLevel === 'URGENT' 
              ? 'bg-red-50 border-red-600' 
              : urgencyLevel === 'SOON'
              ? 'bg-amber-50 border-amber-600'
              : 'bg-blue-50 border-blue-600'
          }`}>
            <div className={`text-xs font-bold mb-1 ${
              urgencyLevel === 'URGENT' ? 'text-red-700' : urgencyLevel === 'SOON' ? 'text-amber-700' : 'text-blue-700'
            }`}>
              {urgencyLevel === 'URGENT' ? '🚨 URGENT' : urgencyLevel === 'SOON' ? '⚠️ IMPORTANT' : 'ℹ️ MONITOR'}
            </div>
            <p className={`m-0 text-xs whitespace-pre-wrap ${
              urgencyLevel === 'URGENT' ? 'text-red-700' : urgencyLevel === 'SOON' ? 'text-amber-700' : 'text-blue-700'
            }`}>
              {urgencyGuidance}
            </p>
          </div>
        )}
        
        {/* Risk badge - display without modifying message text */}
        {!isUser && showRiskBadge && riskLevel && (
          <div className="mt-2">
            <span className={`inline-flex items-center rounded-full px-3 py-1 text-xs font-medium ${
              riskLevel.includes('HIGH') 
                ? 'bg-red-50 text-red-700' 
                : riskLevel.includes('MODERATE')
                ? 'bg-amber-50 text-amber-700'
                : 'bg-emerald-50 text-emerald-700'
            }`}>
              {riskLevel.replace('_RISK', '').replace('_', ' ')}
            </span>
          </div>
        )}
        
        {/* HIGH_RISK Safety Banner - separate from message text */}
        {!isUser && (riskLevel === 'HIGH_RISK' || escalation) && (
          <div className="mt-3 p-2 rounded-lg bg-red-50 border-l-4 border-red-600">
            <p className="m-0 text-sm text-red-700 font-medium">⚠️ Crisis Support Available</p>
            <p className="m-0 text-xs text-red-600 mt-1">
              If you're in immediate danger or thinking about hurting yourself, please contact:
              <br />
              <strong>Kenya Crisis Helpline: 1190</strong> (24/7 free support)
              <br />
              You don't have to face this alone.
            </p>
          </div>
        )}
        
        {/* Follow-up Question */}
        {!isUser && followUpQuestion && (
          <div className="mt-3 p-2 rounded-lg bg-purple-50 border border-purple-200">
            <p className="m-0 text-xs text-purple-700 font-medium mb-1">💬 Follow-up:</p>
            <p className="m-0 text-sm text-purple-900">{followUpQuestion}</p>
            {onFollowUpClick && (
              <button
                onClick={() => onFollowUpClick(followUpQuestion)}
                className="mt-2 text-xs text-purple-700 hover:text-purple-900 underline"
              >
                Click to respond
              </button>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

function QuickPromptChips({ title, blurb, prompts, onSelect, disabled }) {
  if (!Array.isArray(prompts) || prompts.length === 0) {
    return null;
  }

  return (
    <div className="card quick-prompts-card">
      <div className="quick-prompts-header">
        <h2 className="support-title">{title}</h2>
        {blurb && <p className="support-note">{blurb}</p>}
      </div>
      <div className="prompt-chip-list">
        {prompts.map((prompt) => (
          <button
            key={prompt}
            type="button"
            className="prompt-chip"
            onClick={() => onSelect(prompt)}
            disabled={disabled}
          >
            {prompt}
          </button>
        ))}
      </div>
    </div>
  );
}

function InsightsPanel({ analysis, copy }) {
  const humanise = (value) => {
    if (!value || typeof value !== "string") {
      return copy.insightsLowSignal;
    }
    return value
      .toLowerCase()
      .split(/[\s_]+/)
      .map((token) => token.charAt(0).toUpperCase() + token.slice(1))
      .join(" ");
  };

  const symptomText =
    analysis && Array.isArray(analysis.symptoms) && analysis.symptoms.length > 0
      ? analysis.symptoms.join(", ")
      : copy.insightsNoSymptoms;

  return (
    <div className="card insights-card">
      <h2 className="support-title">{copy.insightsTitle}</h2>
      <p className="support-note">{copy.insightsBlurb}</p>
      {analysis ? (
        <dl className="insight-grid">
          <div className="insight-item">
            <dt>{copy.insightsIntentLabel}</dt>
            <dd className="insight-pill">{humanise(analysis.intent)}</dd>
          </div>
          <div className="insight-item">
            <dt>{copy.insightsSentimentLabel}</dt>
            <dd className="insight-pill">{humanise(analysis.sentiment)}</dd>
          </div>
          <div className="insight-item">
            <dt>{copy.insightsRiskLabel}</dt>
            <dd className="insight-pill">{humanise(analysis.risk_level_text)}</dd>
          </div>
          <div className="insight-item">
            <dt>{copy.insightsSymptomsLabel}</dt>
            <dd>{symptomText}</dd>
          </div>
        </dl>
      ) : (
        <p className="insight-empty">{copy.insightsEmpty}</p>
      )}
    </div>
  );
}

function EpdsFlow({ onComplete, userId, onCancel, language, copy }) {
  const [questions, setQuestions] = useState([]);
  const [responses, setResponses] = useState(Array(10).fill(null));
  const [currentIndex, setCurrentIndex] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadQuestions() {
      try {
        setLoading(true);
        const data = await startEpds(language);
        setQuestions(data.questions);
      } catch (err) {
        console.error(err);
        setError(copy.epdsError);
      } finally {
        setLoading(false);
      }
    }
    loadQuestions();
  }, [language, copy.epdsError]);

  const handleSelect = (value) => {
    const updated = [...responses];
    updated[currentIndex] = value;
    setResponses(updated);
  };

  const isLast = currentIndex === questions.length - 1;
  const currentResponse = responses[currentIndex];

  const handleContinue = async () => {
    if (!isLast) {
      setCurrentIndex((prev) => prev + 1);
      return;
    }
    if (responses.some((val) => val === null)) {
      setError(copy.epdsSubmitError);
      return;
    }
    try {
      setLoading(true);
      const data = await submitEpds(responses, userId, language);
      onComplete(data);
    } catch (err) {
      console.error(err);
      setError(copy.epdsSubmitError);
    } finally {
      setLoading(false);
    }
  };

  if (loading && questions.length === 0) {
    return (
      <div className="card">
        <p>{copy.epdsLoading}</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="card card-error">
        <p>{error}</p>
        <button className="btn" type="button" onClick={onCancel}>
          {copy.close}
        </button>
      </div>
    );
  }

  const question = questions[currentIndex];

  return (
    <div className="card epds-flow">
      <div className="epds-header">
        <p className="epds-title">EPDS Mood Check</p>
        <button className="link" type="button" onClick={onCancel}>
          {copy.close}
        </button>
      </div>
      <p className="epds-progress">
        Question {currentIndex + 1} of {questions.length}
      </p>
      <p className="epds-question">{question.text}</p>
      <div className="epds-options">
        {question.options.map((option, idx) => (
          <button
            type="button"
            key={option}
            className={idx === currentResponse ? "option option-selected" : "option"}
            onClick={() => handleSelect(idx)}
          >
            {option}
          </button>
        ))}
      </div>
      <button
        type="button"
        className="btn primary"
        onClick={handleContinue}
        disabled={currentResponse === null || loading}
      >
        {isLast ? copy.submit : copy.next}
      </button>
    </div>
  );
}

export default function ChatWindow({ userId, language, onLanguageChange, conversationKey, cachedMessages, onCacheUpdate = () => {}, onAnalysisUpdate = () => {}, sessionId = null, onSessionIdChange = () => {} }) {
  const [selectedLanguage, setSelectedLanguage] = useState(language);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [showEpds, setShowEpds] = useState(false);
  const [analysis, setAnalysis] = useState(null);
  // Single source of truth for all insights data
  const [insights, setInsights] = useState({
    category: "–",
    mood: "Neutral",
    intent: "–",
    riskLevel: "Unknown",
    responseTime: "–"
  });
  const chatEndRef = useRef(null);
  const hasInitialised = useRef(false);
  const pendingLanguageAnnouncement = useRef(false);
  const messagesRef = useRef([]);
  const appliedCacheRef = useRef(null);
  const inputRef = useRef(null);
  const [loadingSession, setLoadingSession] = useState(false);

  useEffect(() => {
    setSelectedLanguage(language);
  }, [language]);

  const copy = useMemo(() => UI_COPY[selectedLanguage] || UI_COPY.en, [selectedLanguage]);
  const quickPrompts = useMemo(() => {
    if (Array.isArray(copy.quickPrompts) && copy.quickPrompts.length > 0) {
      return copy.quickPrompts;
    }
    return UI_COPY.en.quickPrompts || [];
  }, [copy]);

  // Multilingual input placeholders
  const inputPlaceholder = useMemo(() => {
    const placeholders = {
      en: "Type how you're feeling or ask a question...",
      sw: "Andika unavyojisikia au uliza swali...",
      ki: "Andika ũrĩa ũracĩra kana ũrie kĩũria..."
    };
    return placeholders[selectedLanguage] || placeholders.en;
  }, [selectedLanguage]);

  const latestBotMessage = useMemo(() => {
    for (let idx = messages.length - 1; idx >= 0; idx -= 1) {
      const candidate = messages[idx];
      if (candidate.sender === "bot") {
        return candidate;
      }
    }
    return null;
  }, [messages]);

  const activeDisclaimer =
    latestBotMessage && latestBotMessage.showDisclaimer ? latestBotMessage.disclaimerText : null;

  // Load session messages when sessionId changes
  useEffect(() => {
    async function loadSessionMessages() {
      if (!sessionId) {
        // New session - clear messages and show welcome
        setMessages([createBotMessage(copy.welcome)]);
        return;
      }

      try {
        setLoadingSession(true);
        const session = await fetchChatSession(sessionId, userId);
        
        // Convert session messages to chat window format
        const convertedMessages = session.messages.map(msg => ({
          id: makeId(),
          sender: msg.role === "user" ? "user" : "bot",
          text: msg.content,
          riskLevel: msg.risk_level,
          sources: [],
          escalation: msg.risk_level === "HIGH_RISK",
          analysis: null,
          showRiskBadge: msg.risk_level && msg.risk_level !== "Unknown",
          contextCategory: msg.context_category,
        }));
        
        setMessages(convertedMessages);
      } catch (err) {
        console.error("Failed to load session:", err);
        setMessages([createBotMessage(copy.welcome)]);
      } finally {
        setLoadingSession(false);
      }
    }

    loadSessionMessages();
  }, [sessionId, userId, conversationKey, copy.welcome]); // Removed cachedMessages to prevent loop

  // Sync to cache when messages change
  useEffect(() => {
    if (!conversationKey) return;
    if (messages.length === 0) return;
    
    // Update cache without depending on cachedMessages
    onCacheUpdate(conversationKey, messages);
  }, [messages, conversationKey, onCacheUpdate]);

  useEffect(() => {
    for (let idx = messages.length - 1; idx >= 0; idx -= 1) {
      const candidate = messages[idx];
      if (candidate.sender === "bot" && candidate.analysis) {
        setAnalysis(candidate.analysis);
        return;
      }
    }
    setAnalysis(null);
  }, [messages]);

  // Keep ref in sync for other effects/callbacks
  useEffect(() => {
    messagesRef.current = messages;
  }, [messages]);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, showEpds]);

  const handleLanguageSelect = (value) => {
    // Language change - will apply to next message
    pendingLanguageAnnouncement.current = true;
    setSelectedLanguage(value);
    onLanguageChange(value);
    
    // Optional: Show language change notification
    const languageNames = {
      en: "English",
      sw: "Kiswahili", 
      ki: "Gikuyu"
    };
    
    const announcements = {
      en: `Language changed to ${languageNames[value]}. I'll respond in ${languageNames[value]} from now on.`,
      sw: `Lugha imebadilishwa kuwa ${languageNames[value]}. Nitajibu kwa ${languageNames[value]} kuanzia sasa.`,
      ki: `Rũthiomi rũgarũrĩtwo kũrĩ ${languageNames[value]}. Nĩngũcookia na ${languageNames[value]} kuuma rĩu.`
    };
    
    // Don't show announcement if already in that language
    if (value !== selectedLanguage && messages.length > 0) {
      const announcement = announcements[value] || announcements.en;
      setMessages((prev) => [...prev, createBotMessage(announcement, null, [], false, null, false, false, null)]);
    }
  };

  const handlePromptSelect = (prompt) => {
    setInput(prompt);
    setError("");
    setTimeout(() => {
      inputRef.current?.focus();
    }, 0);
  };

  const handleSend = async () => {
    if (!input.trim() || loading) return;
    
    // CRITICAL: Only send the latest user input, not concatenated history
    const latestUserMessage = input.trim();
    setInput("");
    setError("");

    // Add user message to LOCAL display history only
    const userMessage = { 
      id: makeId(), 
      sender: "user", 
      text: latestUserMessage 
    };
    setMessages((prev) => [...prev, userMessage]);

    try {
      setLoading(true);
      const startTime = performance.now();
      
      // Send ONLY latest message + sessionId + language to backend
      // Backend handles conversation history via MongoDB
      const response = await sendChatMessageV2(
        latestUserMessage,  // Only current message, NOT history
        userId, 
        selectedLanguage,   // Current language for response
        sessionId           // Backend uses this to load conversation history
      );
      
      const endTime = performance.now();
      const responseTimeMs = Math.round(endTime - startTime);
      
      // If this was a new session, notify parent
      if (!sessionId && response.session_id) {
        onSessionIdChange(response.session_id);
      }
      
      // Map backend ChatResponse format to frontend expectations
      // Backend returns: bot_reply, risk_level_text, context_category, analysis, sources, etc.
      const botText = response.bot_reply || response.message || "I'm here to help.";
      const riskLevel = response.risk_level_text || "LOW_RISK";
      const category = response.context_category || "Other";
      const analysis = response.analysis || {};
      const intent = analysis.intent || "unknown";
      const mood = analysis.mood || "Neutral";
      
      // Format category consistently (capitalize first letter, handle underscores)
      const formatCategory = (cat) => {
        if (!cat || cat === "–") return "–";
        return cat
          .toLowerCase()
          .split(/[\s_]+/)
          .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
          .join(" ");
      };
      
      // Update insights state using mapped response fields
      const updatedInsights = {
        category: formatCategory(category),
        mood: mood || "Neutral",
        intent: intent || "unknown",
        riskLevel: riskLevel,
        responseTime: `${response.response_time_ms || responseTimeMs}ms`,
        language: response.language || selectedLanguage,
        usedRag: (response.sources && response.sources.length > 0) || false,
        sources: response.sources || []
      };
      
      setInsights(updatedInsights);
      
      // Create bot message using the correctly mapped fields
      const botMessage = {
        id: makeId(),
        sender: "bot",
        text: botText,
        riskLevel: riskLevel,
        sources: response.sources || [],
        escalation: response.escalation || riskLevel === "HIGH_RISK",
        analysis: analysis,
        showRiskBadge: response.show_risk_badge || riskLevel === "HIGH_RISK" || category === "Crisis",
        showDisclaimer: response.show_disclaimer || category === "Support" || category === "Crisis",
        disclaimerText: response.disclaimer_text || null,
        contextCategory: category,
        responseTimeMs: response.response_time_ms || responseTimeMs,
        urgencyLevel: response.urgency_level || null,
        urgencyGuidance: response.urgency_guidance || null,
        followUpQuestion: response.follow_up_question || null,
      };
      
      setMessages((prev) => [...prev, botMessage]);
      
      // Update parent component with latest analysis data
      onAnalysisUpdate(
        analysis,
        category,
        response.response_time_ms || responseTimeMs
      );
      
      if (response.escalation) {
        setShowEpds(false);
      }
    } catch (err) {
      console.error("Chat error:", err);
      
      // Multilingual error messages - compassionate and supportive
      const errorMessages = {
        en: "I'm having trouble connecting right now. Your feelings still matter — please try again shortly, or reach out to a healthcare provider or someone you trust if things feel very heavy.\n\n🇰🇪 Kenya Crisis Helpline: 1190 (Befrienders Kenya, 24/7 free support)",
        sw: "Nina shida ya kuunganisha sasa hivi. Hisia zako bado ni muhimu — tafadhali jaribu tena baadae, au wasiliana na mtoa huduma wa afya au mtu unayemwamini kama mambo yanazidi kuwa mazito.\n\n🇰🇪 Simu ya Msaada Kenya: 1190 (Befrienders Kenya, msaada wa bure masaa 24)",
        ki: "Ndĩ na ũrĩthio wa kunyiitana rĩu. Ũhoro waku nĩ wa bata - thaayũ geria rĩngĩ thutha-inĩ, kana ũgerere mũtaari wa ũgima kana mũndũ waku wa kĩrathimo ũngĩona ũhoro ũrĩ ũrĩtu mũno.\n\n🇰🇪 Simu ya Ũteithio Kenya: 1190 (Befrienders Kenya, ũteithio wa thayũ masaa 24)"
      };
      
      const errorText = errorMessages[selectedLanguage] || errorMessages.en;
      
      const errorMessage = createBotMessage(
        errorText,
        null,
        [],
        false,
        null,
        false,
        true,
        "If you need immediate support, please don't hesitate to call the helpline or visit your nearest healthcare facility."
      );
      
      setMessages((prev) => [...prev, errorMessage]);
      setError(""); // Clear error banner since we show message in chat
    } finally {
      setLoading(false);
    }
  };

  const handleEpdsComplete = (result) => {
    setShowEpds(false);
    setMessages((prev) => [
      ...prev,
      {
        id: makeId(),
        sender: "bot",
        text: result.feedback_message,
        riskLevel: `${result.risk_level}_RISK`,
        sources: [],
        escalation: result.risk_level === "HIGH",
        analysis: null,
      },
    ]);
  };


  return (
    <div className="w-full rounded-3xl bg-[#FFF9F5] shadow-lg border border-[#F3D9D0] flex flex-col overflow-hidden h-[70vh] lg:h-[75vh]">
      {/* Header */}
      <header className="px-4 pt-4 pb-3 flex items-start justify-between gap-3 border-b border-[#F3D9D0]/50">
        <div>
          <h2 className="text-sm font-semibold text-[#17212B]">Chat with MamiCare</h2>
          <p className="text-xs text-[#5F6C80] mt-0.5">
            Gentle support for pregnancy and early parenting.
          </p>
        </div>
        <LanguageToggle
          selected={selectedLanguage}
          onChange={handleLanguageSelect}
        />
      </header>

      {/* Empty state or messages area */}
      {loadingSession ? (
        <div className="flex-1 flex items-center justify-center py-8">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-neutral-500"></div>
          <span className="ml-3 text-sm text-neutral-600">Loading conversation...</span>
        </div>
      ) : (
        <>
          {messages.length === 0 ? (
            <div className="flex-1 flex items-center justify-center px-6 pt-8 pb-4">
              <h1 className="text-2xl font-semibold text-neutral-900 text-center">
                What can I help with?
              </h1>
            </div>
          ) : (
            <div className="flex-1 overflow-y-auto px-5 pt-5 pb-3 space-y-4" ref={chatEndRef}>
              {messages.map((message) => (
                <MessageBubble 
                  key={message.id} 
                  {...message}
                  onFollowUpClick={(question) => {
                    setInput(question);
                    inputRef.current?.focus();
                  }}
                />
              ))}
              {loading && (
                <div className="flex justify-start">
                  <div className="max-w-[80%] rounded-3xl bg-white text-neutral-900 px-4 py-3 shadow-[0_1px_3px_rgba(0,0,0,0.06)]">
                    <div className="flex items-center gap-2">
                      <div className="flex gap-1">
                        <span className="w-2 h-2 bg-neutral-400 rounded-full animate-bounce" style={{animationDelay: '0ms'}}></span>
                        <span className="w-2 h-2 bg-neutral-400 rounded-full animate-bounce" style={{animationDelay: '150ms'}}></span>
                        <span className="w-2 h-2 bg-neutral-400 rounded-full animate-bounce" style={{animationDelay: '300ms'}}></span>
                      </div>
                      <span className="text-xs text-neutral-500">MamiCare is thinking...</span>
                    </div>
                  </div>
                </div>
              )}
              {activeDisclaimer && (
                <p className="text-xs text-neutral-500 text-center px-4 py-2" role="note">
                  {activeDisclaimer}
                </p>
              )}
            </div>
          )}
        </>
      )}
      
      {/* Suggestion chips - show when empty or few messages */}
      {messages.length <= 1 && (
        <div className="px-4 pb-2 flex flex-wrap gap-2">
          {quickPrompts.map(suggestion => (
            <button
              key={suggestion}
              onClick={() => handlePromptSelect(suggestion)}
              className="rounded-3xl bg-[#FFF7F2] text-neutral-700 text-xs px-3 py-2 hover:bg-[#FFE9E5] transition border border-[#F3D9D0]"
            >
              {suggestion}
            </button>
          ))}
        </div>
      )}

      {/* Input bar - ENLARGED AND PROMINENT */}
      <form onSubmit={(e) => { e.preventDefault(); handleSend(); }} className="px-4 pb-4 pt-3">
        <div className="rounded-3xl bg-white flex items-end gap-3 px-4 py-3 shadow-[0_2px_8px_rgba(0,0,0,0.1)] border border-[#F3D9D0]">
          {/* text input - LARGER with multilingual placeholder */}
          <textarea
            className="flex-1 bg-transparent border-none outline-none text-base text-[#17212B] placeholder:text-neutral-400 px-2 resize-none min-h-[72px] max-h-36 py-2 focus:ring-0"
            placeholder={inputPlaceholder}
            value={input}
            ref={inputRef}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(event) => {
              if (event.key === 'Enter' && !event.shiftKey && !loading && input.trim()) {
                event.preventDefault();
                handleSend();
              }
            }}
            disabled={loading}
            aria-label="Message input"
          />

          {/* send button - LARGER */}
          <button
            type="submit"
            disabled={!input.trim() || loading}
            className="w-11 h-11 shrink-0 rounded-full bg-[#FF6F7D] text-white flex items-center justify-center disabled:opacity-50 hover:bg-[#ff5a6b] transition shadow-md text-lg font-semibold"
          >
            ↑
          </button>
        </div>
        
        {error && (
          <p className="mt-2 text-xs text-center text-red-500" role="alert">
            {error}
          </p>
        )}
        
        <p className="mt-2 text-[10px] text-center text-neutral-400">
          AI can make mistakes. Please double-check responses.
        </p>
      </form>
    </div>
  );
}
