<script lang="ts">
	import ExternalLink from '#lib/ExternalLink.svelte';
	import Panel from '#lib/Panel.svelte';
	import Panels from '#lib/Panels.svelte';
	import SubmitButton from '#lib/SubmitButton.svelte';
	import { wiki } from '#lib/wiki.ts';
</script>

<h1 style="font-size: min(8vw, 6rem)">Welcome</h1>
<p>
	This is the online tool for automated conceptual design of sustainable drinking water treatment
	plants from low-tech.
</p>
<p>
	Based on simple input parameters, various treatment methods are selected and combined to produce
	the cleanest drinking water possible. This online tool focuses exclusively on low-tech methods in
	order to provide as many people as possible with access to clean water by the simplest means.
</p>

<SubmitButton label="Start Analysis" href="/analysis" />

<p>
	For a more accurate result, use the switch in the Top Navigation Bar. If you set it to "Advanced
	View", you will get access to more sophisticated ways to perform the analysis. However, this also
	requires more precise input parameters. <br /> <br />
	A <ExternalLink href={wiki.home}>knowledge base</ExternalLink> is available for more background information
	on the individual technologies.
</p>

<Panels>
	<Panel title="Currently supported treatment methods">
		<ul>
			<li><ExternalLink href={wiki.method('aaa')}>Activated Alumina Adsorption</ExternalLink></li>
			<li>
				<ExternalLink href={wiki.method('biosand-filtration')}>Biosand Filtration</ExternalLink>
			</li>
			<li><ExternalLink href={wiki.method('flocculation')}>Flocculation</ExternalLink></li>
			<li><ExternalLink href={wiki.method('sodis')}>SODIS</ExternalLink></li>
		</ul>
	</Panel>
	<Panel title="Additional treatment methods">
		<ul>
			<li><ExternalLink href={wiki.method('boiling')}>Boiling</ExternalLink></li>
			<li>
				<ExternalLink href={wiki.method('ceramic-pot-filtration')}>
					Ceramic Pot Filtration
				</ExternalLink>
			</li>
			<li><ExternalLink href={wiki.method('chlorination')}>Chlorination</ExternalLink></li>
			<li>
				<ExternalLink href={wiki.method('membrane-filtration')}>Membrane Filtration</ExternalLink>
			</li>
		</ul>
	</Panel>
</Panels>

<p>
	<b>Disclaimer:</b> <br />
	This website does not store any user data. All data entered is only used for analysis and then immediately
	discarded. <br />
	When using external APIs, care has been taken to ensure that they are handled in an equally compliant
	manner. The privacy policies of <ExternalLink href="https://openweather.co.uk/privacy-policy">
		OpenWeatherMap
	</ExternalLink> and <ExternalLink href="https://www.fossgis.de/datenschutzerkl%C3%A4rung/">
		OpenStreetMap
	</ExternalLink> can be viewed on the respective official pages.
	<br /> <br />
	The content of this page runs under the <ExternalLink
		href="https://creativecommons.org/licenses/by-sa/4.0/"
	>
		Creative Commons Attribution-ShareAlike License
	</ExternalLink> and may therefore be remixed, adapted and build upon even for commercial purposes. However
	projects based on this work must give credit to it and carry the same license under the identical terms.
	This license is often compared to “copyleft” free and open source software licenses. All new works will
	carry the same license, so any derivatives will also allow commercial use.
</p>
