"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { Loader2 } from "lucide-react";

export default function ClientLoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    setSubmitting(true);
    setError(null);

    try {
      const response = await fetch("/api/account/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });

      if (!response.ok) {
        const data = await response.json().catch(() => null);
        setError(data?.error ?? "Something went wrong. Please try again.");
        setSubmitting(false);
        return;
      }

      router.push("/account");
      router.refresh();
    } catch {
      setError("Something went wrong. Please try again.");
      setSubmitting(false);
    }
  }

  return (
    <div className="flex min-h-[70vh] items-center justify-center px-6 py-20">
      <form
        onSubmit={handleSubmit}
        className="w-full max-w-sm rounded-lg border border-line bg-cream-100 p-8"
      >
        <h1 className="text-xl font-semibold text-onyx">Client Login</h1>
        <p className="mt-2 text-sm text-onyx/60">
          Track your requests and speed up future submissions.
        </p>

        <label htmlFor="email" className="mt-6 block text-sm font-medium text-onyx/80">
          Email
        </label>
        <input
          id="email"
          type="email"
          autoComplete="email"
          autoFocus
          value={email}
          onChange={(event) => setEmail(event.target.value)}
          className="mt-2 w-full rounded-md border border-line-strong bg-cream px-4 py-3 text-sm text-onyx placeholder:text-onyx/60 focus:outline-none focus:ring-2 focus:ring-gold-text"
        />

        <label htmlFor="password" className="mt-4 block text-sm font-medium text-onyx/80">
          Password
        </label>
        <input
          id="password"
          type="password"
          autoComplete="current-password"
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          className="mt-2 w-full rounded-md border border-line-strong bg-cream px-4 py-3 text-sm text-onyx placeholder:text-onyx/60 focus:outline-none focus:ring-2 focus:ring-gold-text"
        />

        {error && (
          <p className="mt-3 rounded-md border border-red-500/40 bg-red-500/10 px-4 py-2 text-sm text-red-300">
            {error}
          </p>
        )}

        <button
          type="submit"
          disabled={submitting || !email || !password}
          className="mt-6 inline-flex w-full items-center justify-center gap-2 rounded-md bg-cta px-6 py-3 text-sm font-semibold text-cta-ink transition-all hover:bg-cta-hover disabled:cursor-not-allowed disabled:opacity-70"
        >
          {submitting ? <Loader2 size={18} className="animate-spin" /> : "Log In"}
        </button>

        <p className="mt-4 text-center text-xs text-onyx/60">
          Don&apos;t have an account?{" "}
          <Link href="/account/signup" className="text-gold-text hover:underline">
            Create one
          </Link>
        </p>
      </form>
    </div>
  );
}
