'use client'

import { useAuth } from '@/lib/auth-context'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { useState, useEffect } from 'react'

export default function Home() {
  const router = useRouter()
  const [isLogoutLoading, setIsLogoutLoading] = useState(false)
  const [mounted, setMounted] = useState(false)
  const { isAuthenticated, loading, logout } = useAuth()

  useEffect(() => {
    setMounted(true)
  }, [])

  const handleLogout = async () => {
    setIsLogoutLoading(true)
    logout()
    router.push('/')
  }

  if (!mounted || loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-600 to-blue-800">
      {/* Navigation Bar */}
      <nav className="bg-white shadow-md">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex-shrink-0">
              <h1 className="text-2xl font-bold text-blue-600">AI-CRM</h1>
            </div>
            <div className="flex items-center gap-4">
              {isAuthenticated ? (
                <>
                  <Link
                    href="/dashboard"
                    className="px-4 py-2 text-blue-600 hover:text-blue-800 font-medium"
                  >
                    Dashboard
                  </Link>
                  <button
                    onClick={handleLogout}
                    disabled={isLogoutLoading}
                    className="px-6 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors disabled:opacity-50"
                  >
                    {isLogoutLoading ? 'Signing Out...' : 'Sign Out'}
                  </button>
                </>
              ) : (
                <>
                  <Link
                    href="/auth/login"
                    className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium"
                  >
                    Sign In
                  </Link>
                  <Link
                    href="/auth/register"
                    className="px-6 py-2 border-2 border-blue-600 text-blue-600 rounded-lg hover:bg-blue-50 transition-colors font-medium"
                  >
                    Sign Up
                  </Link>
                </>
              )}
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="text-center">
          <h2 className="text-5xl font-bold text-white mb-6">
            Welcome to AI-Powered CRM
          </h2>
          <p className="text-xl text-blue-100 mb-8 max-w-2xl mx-auto">
            Manage your leads, deals, and customers with intelligent AI-powered insights.
            Automate your sales process and close deals faster.
          </p>
          {!isAuthenticated && (
            <div className="flex justify-center gap-4">
              <Link
                href="/auth/login"
                className="px-8 py-3 bg-white text-blue-600 rounded-lg hover:bg-blue-50 transition-colors font-semibold text-lg"
              >
                Sign In
              </Link>
              <Link
                href="/auth/register"
                className="px-8 py-3 bg-blue-500 text-white rounded-lg hover:bg-blue-400 transition-colors font-semibold text-lg border-2 border-white"
              >
                Get Started Free
              </Link>
            </div>
          )}
        </div>

        {/* Features Grid */}
        <div className="grid md:grid-cols-3 gap-8 mt-20">
          <div className="bg-white bg-opacity-10 backdrop-blur p-8 rounded-lg text-white">
            <div className="text-4xl mb-4">🤖</div>
            <h3 className="text-xl font-bold mb-2">AI-Powered</h3>
            <p className="text-blue-100">
              Smart lead scoring and deal insights powered by artificial intelligence
            </p>
          </div>
          <div className="bg-white bg-opacity-10 backdrop-blur p-8 rounded-lg text-white">
            <div className="text-4xl mb-4">📊</div>
            <h3 className="text-xl font-bold mb-2">Analytics</h3>
            <p className="text-blue-100">
              Real-time dashboards and reports to track your sales performance
            </p>
          </div>
          <div className="bg-white bg-opacity-10 backdrop-blur p-8 rounded-lg text-white">
            <div className="text-4xl mb-4">⚡</div>
            <h3 className="text-xl font-bold mb-2">Fast</h3>
            <p className="text-blue-100">
              Lightning-fast performance optimized for your sales team
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
