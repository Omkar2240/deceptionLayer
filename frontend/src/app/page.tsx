'use client';

import { useState } from 'react';
import DeceptionAnalyzer from '@/components/DeceptionAnalyzer';
import Header from '@/components/Header';
import Footer from '@/components/Footer';

export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 dark:from-gray-900 dark:to-indigo-900">
      <Header />
      <main className="container mx-auto px-4 py-8">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-12">
            <h1 className="text-4xl md:text-6xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent mb-4">
              Deception Detection AI
            </h1>
            <p className="text-xl text-gray-600 dark:text-gray-300 max-w-3xl mx-auto">
              Advanced AI-powered deception detection using style-meaning conflict analysis 
              with BERT transformer architecture for real-time text analysis.
            </p>
          </div>
          
          <DeceptionAnalyzer />
        </div>
      </main>
      <Footer />
    </div>
  );
}
