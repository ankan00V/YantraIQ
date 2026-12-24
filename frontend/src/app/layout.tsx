// Copyright (c) 2026 Ankan Ghosh
// All rights reserved.

import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'YantraIQ - Enterprise Asset Management',
  description: 'The predictive layer for every asset your enterprise depends on',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <head>
        <link
          rel="stylesheet"
          href="https://cdn.jsdelivr.net/npm/@fontsource/geist-sans@5.0.1/index.css"
        />
      </head>
      <body>{children}</body>
    </html>
  );
}

