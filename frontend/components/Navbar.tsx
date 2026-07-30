'use client';

import { createClient } from "@/lib/supabase"
import { useAppDispatch, useAppSelector } from "@/store/hook"
import { clearAuth, selectUserEmail } from "@/store/slices/authSlice"
import { BarChart3, Bot, LogOut, MessageSquare, Upload } from "lucide-react"
import Link from "next/link"
import { usePathname } from "next/navigation"
import { useRouter } from "next/navigation"


const navLinks = [
  { href: '/dashboard', label: 'Dashboard', icon: BarChart3 },
  { href: '/chat',      label: 'AI Chat',   icon: MessageSquare },
  { href: '/import',    label: 'Import',    icon: Upload },
]
export default function Navbar() {

    const pathname = usePathname()
    const router = useRouter()
    const dispatch = useAppDispatch()
    const userEmail = useAppSelector(selectUserEmail)
    async function handleSignOut() {
        const supabase = createClient()
        await supabase.auth.signOut()
        dispatch(clearAuth())
        router.push('/login')
    }
  return (
 <nav className="navbar">
      {/* Brand */}
      <Link href="/dashboard" className="navbar-brand">
        <Bot size={22} />
        <span>BizPilot AI</span>
      </Link>
      {/* Nav links */}
      <div className="navbar-links">
        {navLinks.map(({ href, label, icon: Icon }) => (
          <Link
            key={href}
            href={href}
            className={`nav-link ${pathname.startsWith(href) ? 'nav-link-active' : ''}`}
          >
            <Icon size={16} />
            {label}
          </Link>
        ))}
      </div>
      {/* User + sign out */}
      <div className="navbar-right">
        {userEmail && (
          <span className="user-email" title={userEmail}>
            {userEmail}
          </span>
        )}
        <button onClick={handleSignOut} className="btn-signout" title="Sign out">
          <LogOut size={16} />
          Sign out
        </button>
      </div>
    </nav>
  )
}
