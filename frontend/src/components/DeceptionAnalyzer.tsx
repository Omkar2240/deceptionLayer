'use client';

import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  PaperAirplaneIcon, 
  ExclamationTriangleIcon, 
  CheckCircleIcon,
  ClockIcon,
  ChartBarIcon,
  DocumentTextIcon,
  ChatBubbleLeftRightIcon,
  SparklesIcon
} from '@heroicons/react/24/outline';

interface PredictionResult {
  deception_probability: number;
  prediction: 'deceptive' | 'truthful';
  confidence: number;
  prediction_method: string;
  timestamp?: string;
}

interface ConversationAnalysis {
  results: PredictionResult[];
  summary: {
    total_analyzed: number;
    deceptive_count: number;
    truthful_count: number;
    avg_deception_probability: number;
    avg_confidence: number;
  };
}

const API_BASE_URL = 'http://localhost:5000';

export default function DeceptionAnalyzer() {
  const [inputText, setInputText] = useState('');
  const [conversationMessages, setConversationMessages] = useState<string[]>(['']);
  const [result, setResult] = useState<PredictionResult | null>(null);
  const [conversationResult, setConversationResult] = useState<ConversationAnalysis | null>(null);
  const [loading, setLoading] = useState(false);
  const [mode, setMode] = useState<'single' | 'conversation'>('single');
  const [error, setError] = useState<string | null>(null);

  const analyzeSingleText = async () => {
    if (!inputText.trim()) {
      setError('Please enter some text to analyze');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE_URL}/analyze`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ text: inputText }),
      });

      if (!response.ok) {
        throw new Error(`API Error: ${response.status}`);
      }

      const data: PredictionResult = await response.json();
      setResult(data);
    } catch (error) {
      console.error('Error analyzing text:', error);
      setError('Failed to analyze text. Please check if the backend server is running.');
    } finally {
      setLoading(false);
    }
  };

  const analyzeConversation = async () => {
    const validMessages = conversationMessages.filter(msg => msg.trim());
    
    if (validMessages.length === 0) {
      setError('Please add at least one message to analyze');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE_URL}/batch-analyze`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ texts: validMessages }),
      });

      if (!response.ok) {
        throw new Error(`API Error: ${response.status}`);
      }

      const data: ConversationAnalysis = await response.json();
      setConversationResult(data);
    } catch (error) {
      console.error('Error analyzing conversation:', error);
      setError('Failed to analyze conversation. Please check if the backend server is running.');
    } finally {
      setLoading(false);
    }
  };

  const addMessage = () => {
    setConversationMessages([...conversationMessages, '']);
  };

  const updateMessage = (index: number, value: string) => {
    const newMessages = [...conversationMessages];
    newMessages[index] = value;
    setConversationMessages(newMessages);
  };

  const removeMessage = (index: number) => {
    if (conversationMessages.length > 1) {
      const newMessages = conversationMessages.filter((_, i) => i !== index);
      setConversationMessages(newMessages);
    }
  };

  const loadSampleData = () => {
    // Load some sample conversation messages
    const sampleMessages = [  
    "What are your plans for the spring moves?",
    "I'm interested in forming an alliance with you.",
    "I suppose we might be able to work together, but it depends on various factors.",
    "I would never intentionally deceive you, though circumstances might change.",
    "I guarantee absolutely that I will help you, no questions asked."
    ];
    setConversationMessages(sampleMessages);
  };

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return 'text-green-700 font-bold';  // Darker, bolder
    if (confidence >= 0.6) return 'text-yellow-700 font-bold';
    return 'text-red-700 font-bold';
  };

  const getDeceptionColor = (probability: number) => {
    if (probability >= 0.7) return 'text-red-700 font-bold';  // Darker, bolder
    if (probability >= 0.4) return 'text-yellow-700 font-bold';
    return 'text-green-700 font-bold';
  };

  return (
    <div className="space-y-8">
      {/* Mode Selection */}
      <div className="flex justify-center space-x-4">
        <button
          onClick={() => setMode('single')}
          className={`px-6 py-3 rounded-lg font-semibold transition-all duration-200 ${
            mode === 'single'
              ? 'bg-blue-600 text-white shadow-lg'
              : 'bg-white text-gray-700 hover:bg-gray-50'
          }`}
        >
          <DocumentTextIcon className="w-5 h-5 inline mr-2" />
          Single Text Analysis
        </button>
        <button
          onClick={() => setMode('conversation')}
          className={`px-6 py-3 rounded-lg font-semibold transition-all duration-200 ${
            mode === 'conversation'
              ? 'bg-blue-600 text-white shadow-lg'
              : 'bg-white text-gray-700 hover:bg-gray-50'
          }`}
        >
          <ChatBubbleLeftRightIcon className="w-5 h-5 inline mr-2" />
          Conversation Analysis
        </button>
      </div>

      {/* Error Display */}
      <AnimatePresence>
        {error && (
          <motion.div
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg"
          >
            <ExclamationTriangleIcon className="w-5 h-5 inline mr-2" />
            {error}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Single Text Analysis */}
      {mode === 'single' && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-white rounded-xl shadow-lg p-6 space-y-6"
        >
          <div className="space-y-4">
            <label htmlFor="text-input" className="block text-lg font-semibold text-gray-700">
              Enter text to analyze for deception:
            </label>
            <textarea
              id="text-input"
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              placeholder="Type or paste the text you want to analyze here..."
              className="w-full h-32 text-black p-4 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
            <div className="flex justify-between items-center">
              <span className="text-sm text-gray-500">
                {inputText.length} characters, {inputText.split(' ').filter(word => word).length} words
              </span>
              <button
                onClick={analyzeSingleText}
                disabled={loading || !inputText.trim()}
                className="px-6 py-2 bg-blue-600 text-white rounded-lg font-semibold hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors duration-200"
              >
                {loading ? (
                  <>
                    <ClockIcon className="w-5 h-5 inline mr-2 animate-spin" />
                    Analyzing...
                  </>
                ) : (
                  <>
                    <SparklesIcon className="w-5 h-5 inline mr-2" />
                    Analyze Text
                  </>
                )}
              </button>
            </div>
          </div>

          {/* Single Text Results */}
          <AnimatePresence>
            {result && (
              <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.95 }}
                className="bg-gradient-to-r from-blue-50 to-purple-50 rounded-lg p-6 space-y-4"
              >
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div className="space-y-3">
                    <h3 className="text-lg font-semibold text-gray-800">Detection Results</h3>
                    <div className="space-y-2">
                      <div className="flex justify-between items-center">
                        <span className="text-gray-600">Prediction:</span>
                        <span className={`font-bold ${result.prediction === 'deceptive' ? 'text-red-600' : 'text-green-600'}`}>
                          {result.prediction === 'deceptive' ? (
                            <>
                              <ExclamationTriangleIcon className="w-5 h-5 inline mr-1" />
                              Deceptive
                            </>
                          ) : (
                            <>
                              <CheckCircleIcon className="w-5 h-5 inline mr-1" />
                              Truthful
                            </>
                          )}
                        </span>
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-gray-600">Confidence:</span>
                        <span className={`font-bold ${getConfidenceColor(result.confidence)}`}>
                          {(result.confidence * 100).toFixed(1)}%
                        </span>
                      </div>
                    </div>
                  </div>

                  <div className="space-y-3">
                    <h3 className="text-lg font-semibold text-gray-800">Detailed Scores</h3>
                    <div className="space-y-2">
                      <div className="flex justify-between items-center">
                        <span className="text-gray-600">Deception Probability:</span>
                        <span className={`font-bold ${getDeceptionColor(result.deception_probability)}`}>
                          {(result.deception_probability * 100).toFixed(1)}%
                        </span>
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-gray-600">Truthful Probability:</span>
                        <span className="font-bold text-green-00">
                          {((1 - result.deception_probability) * 100).toFixed(1)}%
                        </span>
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-gray-700 font-medium">Prediction Method:</span>
                        <span className="font-bold text-purple-700 text-lg">
                          {result.prediction_method || 'Unknown Method'}
                        </span>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Progress Bars */}
                <div className="space-y-3">
                  <div>
                    <div className="flex justify-between text-sm mb-1">
                      <span>Deception Probability</span>
                      <span>{(result.deception_probability * 100).toFixed(1)}%</span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-red-500 h-2 rounded-full transition-all duration-500"
                        style={{ width: `${result.deception_probability * 100}%` }}
                      ></div>
                    </div>
                  </div>
                  <div>
                    <div className="flex justify-between text-sm mb-1">
                      <span>Confidence Level</span>
                      <span>{(result.confidence * 100).toFixed(1)}%</span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-blue-500 h-2 rounded-full transition-all duration-500"
                        style={{ width: `${result.confidence * 100}%` }}
                      ></div>
                    </div>
                  </div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </motion.div>
      )}

      {/* Conversation Analysis */}
      {mode === 'conversation' && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-white rounded-xl shadow-lg p-6 space-y-6"
        >
          <div className="flex justify-between items-center">
            <h3 className="text-lg font-semibold text-gray-700">Conversation Messages</h3>
            <div className="space-x-2">
              <button
                onClick={loadSampleData}
                className="px-4 py-2 bg-gray-600 text-white rounded-lg font-semibold hover:bg-gray-700 transition-colors duration-200"
              >
                Load Sample
              </button>
              <button
                onClick={addMessage}
                className="px-4 py-2 bg-green-600 text-white rounded-lg font-semibold hover:bg-green-700 transition-colors duration-200"
              >
                Add Message
              </button>
            </div>
          </div>

          <div className="space-y-4">
            {conversationMessages.map((message, index) => (
              <div key={index} className="flex space-x-3">
                <div className="flex-shrink-0 w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                  <span className="text-sm font-semibold text-blue-600">{index + 1}</span>
                </div>
                <textarea
                  value={message}
                  onChange={(e) => updateMessage(index, e.target.value)}
                  placeholder={`Message ${index + 1}...`}
                  className="flex-1 h-20 p-3 border text-black border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
                {conversationMessages.length > 1 && (
                  <button
                    onClick={() => removeMessage(index)}
                    className="flex-shrink-0 px-3 py-2 text-red-600 hover:bg-red-50 rounded-lg transition-colors duration-200"
                  >
                    Remove
                  </button>
                )}
              </div>
            ))}
          </div>

          <div className="flex justify-end">
            <button
              onClick={analyzeConversation}
              disabled={loading || conversationMessages.every(msg => !msg.trim())}
              className="px-6 py-2 bg-blue-600 text-white rounded-lg font-semibold hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors duration-200"
            >
              {loading ? (
                <>
                  <ClockIcon className="w-5 h-5 inline mr-2 animate-spin" />
                  Analyzing...
                </>
              ) : (
                <>
                  <ChartBarIcon className="w-5 h-5 inline mr-2" />
                  Analyze Conversation
                </>
              )}
            </button>
          </div>

          {/* Conversation Results */}
          <AnimatePresence>
            {conversationResult && (
              <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.95 }}
                className="bg-gradient-to-r from-green-50 to-blue-50 rounded-lg p-6 space-y-6"
              >
                {/* Conversation Statistics */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="bg-white rounded-lg p-4 text-center">
                    <div className="text-2xl font-bold text-blue-600">
                      {conversationResult.summary.total_analyzed}
                    </div>
                    <div className="text-sm text-gray-600">Total Messages</div>
                  </div>
                  <div className="bg-white rounded-lg p-4 text-center">
                    <div className="text-2xl font-bold text-red-600">
                      {conversationResult.summary.deceptive_count}
                    </div>
                    <div className="text-sm text-gray-600">Deceptive Messages</div>
                  </div>
                  <div className="bg-white rounded-lg p-4 text-center">
                    <div className="text-2xl font-bold text-green-600">
                      {conversationResult.summary.truthful_count}
                    </div>
                    <div className="text-sm text-gray-600">Truthful Messages</div>
                  </div>
                </div>

                {/* Individual Message Results */}
                <div className="space-y-4">
                  <h4 className="text-lg font-semibold text-gray-800">Individual Message Analysis</h4>
                  {conversationResult.results.map((msgResult, index) => (
                    <div key={index} className="bg-white rounded-lg p-4 border-l-4 border-blue-500">
                      <div className="flex justify-between items-start mb-2">
                        <span className="text-sm font-semibold text-gray-800">Message {index + 1}</span>
                        <span className={`px-2 py-1 rounded-full text-xs font-semibold ${
                          msgResult.prediction === 'deceptive' 
                            ? 'bg-red-100 text-red-600' 
                            : 'bg-green-100 text-green-600'
                        }`}>
                          {msgResult.prediction}
                        </span>
                      </div>
                      <div className="grid grid-cols-3 gap-4 text-sm">
                        <div>
                          <span className="text-gray-600">Deception: </span>
                          <span className="font-semibold text-gray-400">{(msgResult.deception_probability * 100).toFixed(1)}%</span>
                        </div>
                        <div>
                          <span className="text-gray-600">Confidence: </span>
                          <span className="font-semibold text-gray-400">{(msgResult.confidence * 100).toFixed(1)}%</span>
                        </div>
                        <div>
                          <span className="text-gray-600">Method: </span>
                          <span className="font-semibold text-gray-400">{msgResult.prediction_method}</span>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </motion.div>
      )}
    </div>
  );
}
