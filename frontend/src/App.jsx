import { useState } from 'react'
import ChatInterface from './components/ChatInterface'
import './App.css'

function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <header className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">
            Medical Appointment Scheduling
          </h1>
          <p className="text-lg text-gray-600">
            Book your appointment with Dr. Sarah Johnson
          </p>
        </header>

        {/* Main Chat Interface */}
        <div className="max-w-4xl mx-auto">
          <ChatInterface />
        </div>

        {/* Footer */}
        <footer className="text-center mt-12 text-gray-500 text-sm">
          <p>HealthCare Medical Clinic | (555) 123-4567</p>
          <p className="mt-1">
            Emergency Line: (555) 123-9999
          </p>
        </footer>
      </div>
    </div>
  )
}

export default App
