import "./globals.css";

export const metadata = {
  title: "Internal Earnings Tool",
  description: "Search earnings summaries and export PDF reports."
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
