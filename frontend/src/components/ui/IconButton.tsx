import React from 'react'

interface IconButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'default' | 'danger'
  children: React.ReactNode
}

export function IconButton({
  variant = 'default',
  className = '',
  children,
  ...props
}: IconButtonProps) {
  const baseStyles = 'p-2 rounded-lg transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-offset-2'

  const variantStyles = {
    default: 'text-gray-600 hover:bg-gray-100 focus:ring-gray-400',
    danger: 'text-red-600 hover:bg-red-50 focus:ring-red-500',
  }

  return (
    <button
      className={`${baseStyles} ${variantStyles[variant]} ${className}`}
      {...props}
    >
      {children}
    </button>
  )
}
