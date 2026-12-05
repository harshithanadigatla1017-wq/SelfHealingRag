
"use client"

import { useState } from "react"
import {
  Check,
  ChevronDown,
  Copy,
  ShieldAlert,
  ShieldCheck,
} from "lucide-react"

import LogoMark from "@/components/LogoMark"
import SourceCard from "@/components/SourceCard"
import IconButton from "@/components/IconButton"
import { cn } from "@/lib/utils"

function ConfidenceBadge({ confidence, verified }) {
  // Never display confidence for a refused or unverified answer.
  if (!verified || typeof confidence !== "number" || !Number.isFinite(confidence)) {
    return null
  }

  return (
    <span className="inline-flex h-7 items-center rounded-full border border-foreground bg-accent px-3 text-xs font-semibold tabular-nums text-accent-foreground">
      Confidence {Math.round(confidence)}%
    </span>
  )
}

function CriticBadge({ verified, noContext, attempts }) {
  if (noContext) {
    return (
      <span className="inline-flex h-7 items-center gap-1.5 rounded-full bg-muted px-3 text-xs font-medium text-muted-foreground">
        <ShieldAlert className="size-3.5" aria-hidden="true" />
        No supporting context
      </span>
    )
  }

  if (!verified) {
    return (
      <span className="inline-flex h-7 items-center gap-1.5 rounded-full bg-muted px-3 text-xs font-medium text-muted-foreground">
        <ShieldAlert className="size-3.5" aria-hidden="true" />
        Critic NO
      </span>
    )
  }

  return (
    <span className="inline-flex h-7 items-center gap-1.5 rounded-full border border-primary px-3 text-xs font-semibold text-primary dark:text-foreground">
      <ShieldCheck className="size-3.5" aria-hidden="true" />
      {attempts > 1
        ? `Verified after ${attempts} attempts`
        : "Critic YES"}
    </span>
  )
}

function AssistantMessage({ message }) {
  const [copied, setCopied] = useState(false)
  const [showSources, setShowSources] = useState(false)

  const sources = message.sources ?? []
  const paragraphs = (message.content ?? "").split(/\n{2,}/)

  const noContext =
    message.criticReason === "no_supporting_context" ||
    message.status === "no_supporting_context"

  const verified =
    message.validation === "YES" &&
    message.status === "validated" &&
    message.criticPassed === true &&
    message.refused !== true &&
    !noContext

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(message.content ?? "")
      setCopied(true)
      setTimeout(() => setCopied(false), 1500)
    } catch {
      setCopied(false)
    }
  }

  return (
    <div className="flex gap-3 sm:gap-4">
      <LogoMark className="mt-0.5 size-7" />

      <div className="flex min-w-0 flex-1 flex-col gap-4">
        <div
          className={cn(
            "flex flex-col gap-3 text-[15px] leading-relaxed",
            !verified && "text-muted-foreground"
          )}
        >
          {paragraphs.map((paragraph, index) => (
            <p key={index} className="whitespace-pre-line text-pretty">
              {paragraph}
            </p>
          ))}
        </div>

        {/* Validation badges */}
        <div className="flex flex-wrap items-center gap-2">
          <ConfidenceBadge
            confidence={message.confidence}
            verified={verified}
          />

          <CriticBadge
            verified={verified}
            noContext={noContext}
            attempts={message.attempts ?? 1}
          />

          {typeof message.attempts === "number" && (
            <span className="inline-flex h-7 items-center rounded-full bg-muted px-3 text-xs font-medium text-muted-foreground">
              {message.attempts} attempts
            </span>
          )}

          <IconButton
            label={copied ? "Copied" : "Copy answer"}
            side="top"
            onClick={handleCopy}
            className="size-8"
          >
            {copied ? (
              <Check className="size-4" />
            ) : (
              <Copy className="size-4" />
            )}
          </IconButton>
        </div>

        {/* Retrieved sources */}
        {sources.length > 0 && (
          <div className="flex flex-col gap-3">
            <button
              type="button"
              onClick={() => setShowSources((value) => !value)}
              aria-expanded={showSources}
              aria-controls={`sources-${message.id}`}
              className="flex items-center gap-3 self-start rounded-full text-xs font-semibold uppercase tracking-[0.18em]"
            >
              {sources.length}{" "}
              {sources.length === 1 ? "source" : "sources"}

              <span
                className="h-px w-8 bg-foreground/40"
                aria-hidden="true"
              />

              <ChevronDown
                className={cn(
                  "size-4 transition-transform duration-200",
                  showSources && "rotate-180"
                )}
              />
            </button>

            {showSources && (
              <div
                id={`sources-${message.id}`}
                className="grid gap-3 sm:grid-cols-2"
              >
                {sources.map((source, index) => (
                  <SourceCard
                    key={index}
                    index={index + 1}
                    text={typeof source === "string" ? source : String(source)}
                  />
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

export default function Message({ message }) {
  if (message.role === "user") {
    return (
      <div className="flex justify-end">
        <p className="max-w-[85%] whitespace-pre-wrap break-words rounded-2xl rounded-br-md bg-primary px-4 py-3 text-[15px] leading-relaxed text-primary-foreground sm:max-w-[75%]">
          {message.content}
        </p>
      </div>
    )
  }

  return <AssistantMessage message={message} />
}