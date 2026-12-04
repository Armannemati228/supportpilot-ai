import "./globals.css";

export const metadata = {
  title: "SupportPilot AI",
  description: "Customer support assistant demo",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
