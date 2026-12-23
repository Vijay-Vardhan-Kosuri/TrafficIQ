import React from "react";
import { Link } from "react-router-dom";

interface ErrorPageProps {
  message?: string;
}

export const ErrorPage: React.FC<ErrorPageProps> = ({ message }) => (
  <div className="tiq-card" style={{ maxWidth: 540, margin: "40px auto", textAlign: "center", padding: 36 }}>
    <h1 style={{ marginTop: 0, color: "var(--accent-crimson)" }}>Application Error</h1>
    <p style={{ color: "var(--text-secondary)" }}>
      {message || "An unexpected client rendering error occurred. Please reload or return to the dashboard."}
    </p>
    <Link to="/" className="tiq-btn tiq-btn-primary">Return to Dashboard</Link>
  </div>
);

export class AppErrorBoundary extends React.Component<
  { children: React.ReactNode },
  { hasError: boolean; errorMsg: string }
> {
  constructor(props: { children: React.ReactNode }) {
    super(props);
    this.state = { hasError: false, errorMsg: "" };
  }

  static getDerivedStateFromError(error: Error) {
    return { hasError: true, errorMsg: error.message };
  }

  render() {
    if (this.state.hasError) {
      return <ErrorPage message={this.state.errorMsg} />;
    }
    return this.props.children;
  }
}
