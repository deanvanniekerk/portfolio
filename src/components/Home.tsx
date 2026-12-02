import avatar from '../assets/avatar.webp'
import { emailUrl, githubUrl, linkedinUrl, projects } from '../data/projects'
import { LinkIcon } from './LinkIcon'

export function Home() {
  return (
    <>
      <section className="hero container" id="hero" aria-labelledby="intro-title">
        <div className="hero-copy">
          <p className="eyebrow">Senior full-stack engineer</p>
          <h1 id="intro-title">Full-stack engineering.<br /><span>End-to-end ownership</span></h1>
          <p className="hero-description">From payments and real-time trading to factory operations, I turn complex requirements into software people use every day.</p>
          <div className="actions">
            <a className="button primary" href="#projects">Explore my work <span aria-hidden="true">↗</span></a>
            <a className="text-link" href={githubUrl} target="_blank" rel="noreferrer"><LinkIcon kind="source" /> GitHub</a>
          </div>
        </div>
        <div className="portrait">
          <img src={avatar} alt="Dean van Niekerk" width="480" height="480" fetchPriority="high" />
        </div>
      </section>

      <section className="selected-work container" id="projects" aria-labelledby="work-title">
        <div className="section-heading">
          <h2 id="work-title">Selected work</h2>
          <p>Three domains, the same job: own the interface, the API and the delivery.</p>
        </div>
        <div className="work-grid">
          {projects.map((project, index) => (
            <article key={project.slug} className={`work-item ${index === 0 ? 'work-item-featured' : ''}`}>
              <a className={`work-image work-image-${project.slug}`} href={`#work/${project.slug}`} tabIndex={-1} aria-hidden="true">
                {project.slug === 'k53-study-guide' ? (
                  <div className="phone-pair">
                    {project.screenshots.slice(0, 2).map((screen) => <img key={screen.src} src={screen.src} alt="" loading="lazy" width="390" height="844" />)}
                  </div>
                ) : <img src={project.screenshots[0].src} alt="" loading="lazy" width="1600" height="900" />}
              </a>
              <div className="work-copy">
                <p className="project-category">{project.category}</p>
                <h3><a href={`#work/${project.slug}`}>{project.name}<span aria-hidden="true">↗</span></a></h3>
                <p>{project.summary}</p>
                <p className="project-proof">{project.proof}</p>
                <ul className="stack-list" aria-label={`${project.name} technologies`}>
                  {project.stack.slice(0, 4).map((tech) => <li key={tech}>{tech}</li>)}
                </ul>
                <div className="work-links">
                  <a className="pill" href={`#work/${project.slug}`}>Case study</a>
                  {project.links.filter((link) => link.kind === 'source' || link.kind === 'live').map((link) => (
                    <a key={link.url} className={`pill ${link.kind === 'source' ? 'pill-source' : ''}`} href={link.url} target="_blank" rel="noreferrer"><LinkIcon kind={link.kind} /> {link.label}</a>
                  ))}
                </div>
              </div>
            </article>
          ))}
        </div>
      </section>

      <section className="experience container" id="experience" aria-labelledby="experience-title">
        <h2 id="experience-title">Experience</h2>
        <div className="experience-list">
          <article className="experience-row">
            <div className="experience-period">Dec 2026 - present</div>
            <div><h3>Peach Payments</h3><p className="role">Senior Software Engineer</p></div>
            <div><p>Online payments for businesses across Africa.</p><a className="inline-link" href="https://www.peachpayments.com" target="_blank" rel="noreferrer">About Peach Payments ↗</a></div>
          </article>
          <article className="experience-row">
            <div className="experience-period">May 2026 - Nov 2026</div>
            <div><h3>Jedidiah Equipment</h3><p className="role">Full-stack engineer / Contract</p></div>
            <p>Worked directly with the business to build the operations platform it runs on daily: web, mobile, API and data. <a href="#work/jedidiahops">View the work ↗</a></p>
          </article>
          <article className="experience-row">
            <div className="experience-period">Oct 2024 - Jun 2026</div>
            <div><h3>Edge</h3><p className="role">Senior Software Engineer</p></div>
            <p>Real-time trading, market discovery and charting for a crypto trading platform, in a small distributed product team. <a href="#work/edge">View the work ↗</a></p>
          </article>
          <article className="experience-row">
            <div className="experience-period">Jun 2020 - Oct 2024</div>
            <div><h3>Monax Labs</h3><p className="role">Team Lead / Senior Software Engineer</p></div>
            <div><p>Led a team of six building Aspen, a creator-commerce and membership platform: white-label storefronts, minting and decentralised trading, with code review and mentoring throughout.</p><a className="inline-link" href="https://aspenft.io" target="_blank" rel="noreferrer">About Aspen ↗</a></div>
          </article>
          <article className="experience-row">
            <div className="experience-period">Oct 2018 - Jun 2020</div>
            <div><h3>Kurtosys Systems</h3><p className="role">Senior Software Engineer</p></div>
            <div><p>Full-stack features for financial-services clients including BMO, Federated Hermes and Bank of America Merrill Lynch.</p><a className="inline-link" href="https://kurtosys.com" target="_blank" rel="noreferrer">About Kurtosys ↗</a></div>
          </article>
        </div>
      </section>

      <section className="about container" id="about" aria-labelledby="about-title">
        <div className="about-intro">
          <h2 id="about-title">Hands-on, across<br />the whole product.</h2>
          <p>I’m Dean, a software engineer based in Port Elizabeth, South Africa. I work best close to the problem, responsible for both the technical decisions and the software that ships.</p>
          <p>Eight-plus years of product engineering, remote in international teams since 2018, with a mobile product I run myself on the side.</p>
          <a className="text-link" href={githubUrl} target="_blank" rel="noreferrer"><LinkIcon kind="source" /> Explore my GitHub ↗</a>
        </div>
        <div className="capabilities" id="skills">
          <div><h3>Interfaces that handle complexity</h3><p>React, Next.js, TypeScript and React Native. Data-heavy screens, real-time state and mobile workflows.</p></div>
          <div><h3>APIs and data that hold together</h3><p>Node.js, PostgreSQL, tRPC and GraphQL. Shared schemas, permissions, event-driven systems and business rules.</p></div>
          <div><h3>Delivery beyond the feature</h3><p>Docker, AWS, Azure and Railway. Monitoring, releases and maintenance: the work continues after the first deployment.</p></div>
          <div id="ai-workflow"><h3>AI, with engineering accountability</h3><p>I work with Codex and Claude for exploration, implementation and review. I check the code, test the behaviour and own the result.</p></div>
        </div>
      </section>

      <section className="contact container" id="connect" aria-labelledby="contact-title">
        <h2 id="contact-title">Get in touch.</h2>
        <a className="contact-email" href={emailUrl}>dean@vanniekerk.online <span aria-hidden="true">↗</span></a>
        <div className="contact-details"><p>Based in Port Elizabeth, South Africa (UTC+2).</p><a href={linkedinUrl} target="_blank" rel="noreferrer">Connect on LinkedIn ↗</a></div>
      </section>
    </>
  )
}
