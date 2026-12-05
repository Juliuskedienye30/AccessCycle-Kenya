import React from 'react';

/** Catches rendering errors so one broken screen never leaves the user with a blank page. */
export default class ErrorBoundary extends React.Component {
  state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  componentDidCatch(error) {
    console.error('UI error:', error);
  }

  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <main id="main" tabIndex={-1} role="alert">
        <h1>Something went wrong</h1>
        <p>Your information is safe. Please reload the page. If this keeps happening, contact us from the footer link.</p>
        <button className="btn" onClick={() => window.location.assign('/')}>Reload INUA</button>
      </main>
    );
  }
}
