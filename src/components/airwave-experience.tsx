"use client";

import { ConnectButton } from "@rainbow-me/rainbowkit";
import {
  ArrowDown,
  ArrowUpRight,
  AudioWaveform,
  BookOpen,
  CandlestickChart,
  Check,
  CircleDot,
  Clock3,
  ExternalLink,
  KeyRound,
  LoaderCircle,
  Radio,
  Satellite,
  Search,
  Shield,
  TicketCheck,
  WalletCards,
  Waves,
} from "lucide-react";
import { appSpec } from "@/lib/domain-spec";
import { contractAddress, contractExplorerUrl } from "@/lib/deployment";
import { ContractField, useDomainRuntime } from "@/lib/domain-runtime";

export function AdVerbatimAircheck() {
  const desk = useDomainRuntime();
  return (
    <main
      className="airwave-site"
      id="top"
      data-landing="broadcast-frequency-aircheck"
      data-palette="17-adverbatim-colorhunt-combination"
      data-design-reference={appSpec.reference}
    >
      <header className="airwave-nav">
        <a className="airwave-brand" href="../">
          <span>AV</span>
          <b>{appSpec.brand}</b>
        </a>
        <div className="airwave-wallet">
          <ConnectButton showBalance={false} />
        </div>
      </header>
      <section className="airwave-hero">
        <div className="airwave-media">
          <video src={appSpec.media} autoPlay muted loop playsInline />
          <span className="airwave-media-grid" />
        </div>
        <div className="airwave-reticle">
          <i />
          <i />
          <i />
        </div>
        <div className="airwave-hero-copy">
          <p className="airwave-kicker">
            <CircleDot size={14} /> {appSpec.kicker}
          </p>
          <h1>{appSpec.brand}</h1>
          <h2>{appSpec.headline}</h2>
          <p className="airwave-lede">{appSpec.description}</p>
          <div className="airwave-hero-actions">
            <a href="./">
              {appSpec.primary} <ArrowDown size={16} />
            </a>
            <a href={contractExplorerUrl} target="_blank" rel="noreferrer">
              Verified contract <ArrowUpRight size={16} />
            </a>
          </div>
        </div>
        <aside className="airwave-signal">
          <span>
            <Radio size={14} /> Studionet live
          </span>
          <b>
            {contractAddress.slice(0, 8)}...{contractAddress.slice(-6)}
          </b>
          <small>Source-verified deployment</small>
        </aside>
        <ol className="airwave-spectrum">
          <li>88.1</li>
          <li>94.7</li>
          <li>101.3</li>
          <li>LIVE</li>
        </ol>
      </section>
      <section className="airwave-workflow" id="workflow">
        <header>
          <AudioWaveform size={26} />
          <div>
            <span>Signal path / 01</span>
            <h2>Script to invoice gate</h2>
          </div>
        </header>
        <div className="airwave-steps">
          {appSpec.steps.map(([number, title, copy]) => (
            <article key={number}>
              <header>
                <b>{number}</b>
                <i />
              </header>
              <h3>{title}</h3>
              <p>{copy}</p>
            </article>
          ))}
        </div>
        <dl className="airwave-stats">
          {appSpec.stats.map(([value, label]) => (
            <div key={label}>
              <dt>{value}</dt>
              <dd>{label}</dd>
            </div>
          ))}
        </dl>
      </section>
      <section className="airwave-studio" id="studio">
        <header className="airwave-studio-head">
          <div>
            <span>Broadcast control</span>
            <h2>{appSpec.workspace}</h2>
          </div>
          <p>{appSpec.workspaceCopy}</p>
          <a href={contractExplorerUrl}>
            <ExternalLink size={14} /> Carrier record
          </a>
        </header>
        <div
          className="airwave-workarea"
          data-contract-surface="airwave-broadcast-frequency-stage"
        >
          <fieldset className="airwave-operations">
            <legend>Channel bank</legend>
            {desk.writes.map((action, index) => (
              <label
                key={action.name}
                className={action.name === desk.activeWrite ? "active" : ""}
              >
                <input
                  type="radio"
                  name="airwave-command"
                  value={action.name}
                  checked={action.name === desk.activeWrite}
                  onChange={() => desk.chooseWrite(action.name)}
                />
                <b>CH {index + 1}</b>
                <span>{action.label}</span>
                <i />
              </label>
            ))}
          </fieldset>
          <form className="airwave-composer" onSubmit={desk.submitWrite}>
            <div className="airwave-waveform">
              {Array.from({ length: 18 }, (_, index) => (
                <i key={index} />
              ))}
            </div>
            <header>
              <span>On-air command</span>
              <h3>{desk.writeAction.label}</h3>
              <p>{desk.writeAction.description}</p>
            </header>
            <div className="airwave-fields">
              {desk.writeAction.fields.map((field) => (
                <ContractField
                  key={field.name}
                  prefix="airwave"
                  field={field}
                  value={desk.writeValues[field.name] ?? ""}
                  onChange={(value) => desk.setWriteField(field.name, value)}
                />
              ))}
            </div>
            <button
              className="airwave-sign"
              type="submit"
              disabled={!desk.connected || desk.status.stage === "finalizing"}
            >
              {desk.status.stage === "finalizing" ? (
                <LoaderCircle className="spin" size={17} />
              ) : desk.status.stage === "finalized" ? (
                <Check size={17} />
              ) : (
                <WalletCards size={17} />
              )}{" "}
              {desk.status.stage === "finalizing"
                ? "Awaiting consensus"
                : desk.connected
                  ? "Sign on Studionet"
                  : "Connect wallet to sign"}
            </button>
            {desk.status.error ? (
              <p className="airwave-error" role="alert">
                {desk.status.error}
              </p>
            ) : null}
            {desk.status.hash ? (
              <a
                className="airwave-tx"
                href={
                  "https://explorer-studio.genlayer.com/transactions/" +
                  desk.status.hash
                }
                target="_blank"
                rel="noreferrer"
              >
                Transaction {desk.status.hash.slice(0, 12)}...{" "}
                <ArrowUpRight size={14} />
              </a>
            ) : null}
          </form>
          <aside className="airwave-inspector">
            <header>
              <span>Monitor return</span>
              <AudioWaveform size={18} />
            </header>
            <fieldset className="airwave-read-tabs">
              <legend>Return frequency</legend>
              {desk.reads.map((action) => (
                <label
                  key={action.name}
                  className={action.name === desk.activeRead ? "active" : ""}
                >
                  <input
                    type="radio"
                    name="airwave-read"
                    value={action.name}
                    checked={action.name === desk.activeRead}
                    onChange={() => desk.chooseRead(action.name)}
                  />
                  <span>{action.label}</span>
                </label>
              ))}
            </fieldset>
            <form onSubmit={desk.inspect}>
              {desk.readAction.fields.map((field) => (
                <ContractField
                  key={field.name}
                  prefix="airwave"
                  field={field}
                  value={desk.readValues[field.name] ?? ""}
                  onChange={(value) => desk.setReadField(field.name, value)}
                />
              ))}
              <button className="airwave-inspect">
                <Radio size={16} />
                Monitor state
              </button>
            </form>
            <div className="airwave-result" aria-live="polite">
              {desk.readState.error ? (
                <p className="airwave-error">{desk.readState.error}</p>
              ) : desk.readState.data !== undefined ? (
                <pre>{JSON.stringify(desk.readState.data, null, 2)}</pre>
              ) : (
                <p>
                  Select a lens, provide its identifier, and inspect verified
                  on-chain state.
                </p>
              )}
            </div>
          </aside>
        </div>
      </section>
      <footer className="airwave-footer">
        <div>
          <b>{appSpec.brand}</b>
          <span>Built on GenLayer Studionet</span>
        </div>
        <p>Design direction: {appSpec.reference}</p>
        <a href="../">
          Landing page <ArrowUpRight size={14} />
        </a>
      </footer>
    </main>
  );
}
