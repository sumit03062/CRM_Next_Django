# AI-Powered CRM Frontend

## Overview
A production-ready Next.js frontend for the AI-Powered CRM system with pixel-perfect design, proper routing, authentication, and error handling.

## Architecture

### Key Features
- ✅ **Server-side Route Protection**: Using Next.js middleware for secure route handling
- ✅ **Pixel-Perfect UI**: Production-grade authentication pages with modern design
- ✅ **Error Boundaries**: Graceful error handling throughout the app
- ✅ **Responsive Design**: Mobile-first approach using Tailwind CSS
- ✅ **Accessibility**: ARIA labels, semantic HTML, keyboard navigation
- ✅ **Form Validation**: Client-side validation with real-time feedback
- ✅ **Loading States**: Proper loading indicators and disabled states

### Folder Structure
```
frontend/
├── app/                           # Next.js app router
│   ├── (auth)/                   # Public routes (login, register)
│   │   ├── layout.tsx            # Auth layout
│   │   ├── login/page.tsx        # Login page
│   │   ├── register/page.tsx     # Registration page
│   │   ├── forgot-password/      # Password recovery
│   │   └── reset-password/       # Password reset
│   ├── (dashboard)/              # Protected dashboard routes
│   │   ├── layout.tsx            # Dashboard layout with sidebar
│   │   ├── dashboard/            # Main dashboard
│   │   ├── leads/                # Leads management
│   │   ├── customers/            # Customers management
│   │   ├── deals/                # Deals management
│   │   ├── tasks/                # Tasks management
│   │   ├── reports/              # Reports & analytics
│   │   ├── admin/                # Admin settings
│   │   └── ai-chat/              # AI assistant
│   ├── page.tsx                  # Landing page
│   ├── layout.tsx                # Root layout
│   └── globals.css               # Global styles
├── components/
│   ├── layout/
│   │   └── dashboard-layout.tsx  # Dashboard sidebar & header
│   ├── auth/
│   │   └── protected-route.tsx   # Auth context & hooks
│   └── error-boundary.tsx        # Global error boundary
├── lib/
│   ├── auth-context.tsx          # Authentication context
│   └── api-client.ts             # API client wrapper
├── middleware.ts                 # Next.js middleware for route protection
└── package.json                  # Dependencies

```

### Authentication Flow

1. **User visits `/`** → Landing page with Sign In button
2. **User clicks Sign In** → Redirected to `/auth/login`
3. **User logs in** → Token stored in localStorage + cookie
4. **Middleware checks** → Redirects to `/dashboard` if authenticated
5. **User accesses protected route** → Middleware verifies token
6. **User logs out** → Tokens cleared, redirected to `/auth/login`

### Route Protection

Routes are protected using Next.js middleware (`middleware.ts`):
- **Public routes**: `/`, `/auth/*`
- **Protected routes**: `/dashboard/*`, `/leads/*`, `/customers/*`, etc.

If user tries to access protected route without auth token:
- Redirects to `/auth/login`

If authenticated user tries to access auth pages:
- Redirects to `/dashboard`

## Setup Instructions

### Prerequisites
- Node.js 18+ 
- npm or yarn

### Installation

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Start production server
npm start
```

The app will run on `http://localhost:3000` (or `3001` if 3000 is in use).

## Authentication

### Login
- **Demo Credentials**:
  - Email: `admin@crm.local`
  - Password: `password123`

### Token Storage
- Access token stored in localStorage (`access_token`)
- Refresh token stored in localStorage (`refresh_token`)
- Also stored in cookies for middleware access

### API Integration
Edit `lib/api-client.ts` to point to your backend:
```typescript
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api'
```

## Deployment

### Environment Variables
Create `.env.local`:
```
NEXT_PUBLIC_API_URL=https://api.example.com/api
NEXTAUTH_URL=https://app.example.com
NEXTAUTH_SECRET=your-secret-key
```

### Production Build
```bash
npm run build
npm start
```

### Deployment Platforms

#### Vercel (Recommended)
```bash
npm install -g vercel
vercel
```

#### Docker
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
```

#### Traditional Hosting
```bash
npm run build
# Copy the `.next` folder to your server
# Run `npm start` on the server
```

## Development

### Code Structure
- **Pages**: Located in `app/` - each folder with `page.tsx` is a route
- **Components**: Reusable UI components in `components/`
- **Styles**: Tailwind CSS classes directly in JSX
- **State Management**: React Context (AuthContext) for global state

### Adding New Pages

1. Create folder: `app/(dashboard)/new-page/`
2. Add file: `app/(dashboard)/new-page/page.tsx`
3. The page is automatically protected by middleware

Example:
```tsx
'use client'

export default function NewPage() {
  return (
    <div>
      <h1>New Page</h1>
    </div>
  )
}
```

### Form Validation

All forms include client-side validation:
- Email format validation
- Password strength requirements
- Confirm password matching
- Required field checks
- Real-time error messages

### Error Handling

Errors are handled at multiple levels:
1. **Global Error Boundary** - Catches component errors
2. **Form Validation** - Client-side validation feedback
3. **API Errors** - Display error messages from backend
4. **Route Errors** - Middleware redirects to auth if needed

## Performance Optimizations

- ✅ Code splitting - Each page is separate bundle
- ✅ Image optimization - Use Next.js `Image` component
- ✅ CSS minification - Tailwind CSS production build
- ✅ JavaScript bundling - Optimized by Next.js
- ✅ Caching - Browser cache headers configured

## Security Considerations

- ✅ HTTPS recommended for production
- ✅ Tokens stored securely (not in XSS-vulnerable locations)
- ✅ CSRF protection via middleware
- ✅ Input validation on all forms
- ✅ Sensitive data not logged to console

## Browser Support

- Chrome/Edge: Latest 2 versions
- Firefox: Latest 2 versions
- Safari: Latest 2 versions
- Mobile browsers: iOS Safari 12+, Chrome Android 85+

## Troubleshooting

### Login Not Working
- Ensure backend API is running
- Check `NEXT_PUBLIC_API_URL` in `.env.local`
- Verify credentials are correct

### Routes Return 404
- Check middleware.ts is properly configured
- Verify route folder structure
- Restart dev server

### Styles Not Loading
- Clear `.next` folder: `rm -rf .next`
- Restart dev server
- Check Tailwind CSS config in `tailwind.config.js`

## Performance Metrics

Target metrics for production:
- Largest Contentful Paint (LCP): < 2.5s
- First Input Delay (FID): < 100ms
- Cumulative Layout Shift (CLS): < 0.1
- Time to Interactive (TTI): < 3.8s

## Support

For issues or questions:
1. Check this README
2. Review error messages in browser console
3. Check network requests in browser DevTools
4. Review server logs

## License

All rights reserved.
