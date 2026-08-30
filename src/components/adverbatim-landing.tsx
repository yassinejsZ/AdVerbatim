"use client";

import { ConnectButton } from "@rainbow-me/rainbowkit";
import { ArrowRight, AudioLines, Mic2, Radio, ReceiptText } from "lucide-react";
import { appSpec } from "@/lib/domain-spec";
import { contractAddress } from "@/lib/deployment";

const wave = [22,44,68,35,82,52,30,74,92,48,64,28,58,86,43,70,34,54,78,26,61,88,46,32];

export function AdVerbatimLanding() {
  return (
    <main className="av-landing" data-landing="broadcast-cue-waveform" data-palette="17-adverbatim-colorhunt-combination">
      <header className="av-transport">
        <a className="av-brand" href="./"><span>AV</span><b>AdVerbatim</b></a>
        <ConnectButton showBalance={false}/>
      </header>
      <section className="av-stage">
        <div className="av-frequency"><span>88.1</span><span>94.7</span><span>101.3</span><b>ON AIR</b><a className="av-tune" href="./app/"><Radio size={14}/><strong>TUNE AIRCHECK</strong><ArrowRight size={15}/></a></div>
        <div className="av-wave" aria-label="Timed sponsor cue waveform">{wave.map((height,index)=><i key={index} style={{height:`${height}%`}}/>)}</div>
        <span className="av-cue av-cue-one"><b>00:18</b> REQUIRED PHRASE</span>
        <span className="av-cue av-cue-two"><b>00:42</b> CTA WINDOW</span>
        <article className="av-copy">
          <p><Radio size={16}/> {appSpec.kicker}</p>
          <h1>The contract is<br/><em>heard</em> in every cue.</h1>
          <span>{appSpec.description}</span>
        </article>
        <aside className="av-meter"><span>EPISODE LOCK</span><strong>-12.4 LUFS</strong><i/><small>{contractAddress.slice(0,8)}...{contractAddress.slice(-6)}</small></aside>
      </section>
      <section className="av-signal" id="signal">
        <header><AudioLines size={28}/><div><span>SPONSOR SIGNAL PATH</span><h2>Script, tape, invoice.</h2></div></header>
        <ol>{appSpec.steps.map(([number,title,copy],index)=><li key={number}><span>{index===0?<Mic2/>:index===2?<ReceiptText/>:<Radio/>}</span><b>{number}</b><div><h3>{title}</h3><p>{copy}</p></div></li>)}</ol>
      </section>
    </main>
  );
}
