import time
from agents import trace, Runner
from ddgs import DDGS
from Research_Agents import search_agent, synthesis_agent
from Research_Agents.followup_agent import FollowUpDecisionResponse, follow_up_decision_agent
from Research_Agents.synthesis_agent import synthesis_agent
from Research_Agents.search_agent import search_agent
from Research_Agents.query_agent import QueryResponse, query_agent
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

from models import SearchResult
from utils.report_saver import save_report_as_docx


console = Console()

class ResearchCoordinator:
    def __init__(self, query: str):
        self.query = query
        self.search_results = []
        self.iteration = 1

    


    async def research(self) -> str:
        with trace("Deep Research Workflow"):
            query_response = await self.generate_queries()

            await self.perform_research_for_queries(queries = query_response.queries)

            while self.iteration < 3:
                decision_response = await self.generate_followup()
                if not decision_response.should_follow_up:
                    console.print("[bold green]✓ No further research needed Synthesizing report....[/bold green]")
                    break

                self.iteration += 1
                console.print(f"[cyan]Conducting follow-up research (Iteration {self.iteration})...[/cyan]")
                await self.perform_research_for_queries(queries = decision_response.follow_up_queries)
                


            final_report = await self.synthsis_report()

            console.print("\n[bold green]✓ Research Complete!:[/bold green]")
            console.print(Markdown(final_report))  
            save_report_as_docx(final_report, self.query)
          

            return final_report
    
    async def generate_queries(self) -> QueryResponse:
        with console.status("[bold cyan]Analyzing query...[/bold cyan]") as status:
            
            # Run the query agent
            result = await Runner.run(query_agent, input=self.query)
            
            # Display the results
            console.print(Panel(f"[bold cyan]Query Analysis[/bold cyan]"))
            console.print(f"[yellow]Thoughts:[/yellow] {result.final_output.thoughts}")
            console.print("\n[yellow]Generated Search Queries:[/yellow]")
            for i, query in enumerate(result.final_output.queries, 1):
                console.print(f"  {i}. {query}")
            
            return result.final_output
        
    def duckduckgo_search(self, query: str):
        try:
            
            # Correct usage for ddgs package
            with DDGS() as ddgs:
                results = list(ddgs.text(
                    query=query,
                    region="us-en",
                    safesearch="moderate",
                    timelimit="m",  # focus on recent results
                    max_results=1
                ))

            filtered_results = []
            for result in results:
                title = result.get("title", "").lower()
                href = result.get("href", "")
                # Filter out non-English, irrelevant or empty results
                if not href or any(domain in href for domain in ["baidu", "zhihu", "weibo", "reddit", "facebook"]):
                    continue
                if "?" in href or len(title.strip()) < 5:
                    continue
                filtered_results.append(result)

            return filtered_results[:3]  # limit to top 3 clean results
        except Exception as e:
            console.print(f"[bold red]Error during search:[/bold red] {e}")
            return []

        
    async def perform_research_for_queries(self, queries: list[str]) -> None:

        # get all the search results
        all_search_results = {}

        for query in queries:
            search_results = self.duckduckgo_search(query)
            all_search_results[query] = search_results


        for query in queries:
            console.print(f"[bold cyan]Searching for: [/bold cyan] {query}")

            for result in all_search_results[query]:
                
                console.print(f"[bold green]Title:[/bold green] {result['title']}")
                console.print(f"[dim]URL:[/dim] {result['href']}")
                console.print(f"[cyan]Analyzing content...[/cyan]")
                
                start_analysis_time = time.time()
                search_input = f"{result['title']}\nURL: {result['href']}"
                agent_result = await Runner.run(search_agent, input=search_input)
                analysis_time = time.time() - start_analysis_time


                search_result = SearchResult(
                    title=result['title'],
                    url=result['href'],
                    summary=agent_result.final_output
                )
                self.search_results.append(search_result)

                summary_preview = agent_result.final_output[:200] + "..." if len(agent_result.final_output) > 200 else agent_result.final_output
                
                console.print(f"[bold green]Summary:[/bold green] {summary_preview}")
                console.print(f"[dim]Analysis completed in :[/dim] {analysis_time:.2f} seconds")

        console.print(f"\n[bold green]✓ Research Complete![/bold green] Found {len(all_search_results)} sources across {len(queries)} queries.")


    async def synthsis_report(self) -> str:
        with console.status("[bold cyan]Synthesizing research findings...[/bold cyan]") as status:
            finding_text = f"Query: {self.query}\n\nSearch Results:\n"
            for i, results in enumerate(self.search_results, 1):
                finding_text += f"\n{i}. Title: {results.title}\nURL: {results.url}\nSummary: {results.summary}\n"       

            result = await Runner.run(synthesis_agent, input=finding_text)
            return result.final_output

    
    async def generate_followup(self) -> FollowUpDecisionResponse:
        with console.status("[bold cyan]Evaluating if more research is needed...[/bold cyan]") as status:
            finding_text = f"Orignal Query: {self.query}\n\nCurrent Findings:\n"
            for i, result in enumerate(self.search_results, 1):
                finding_text += f"\n{i}. Title: {result.title}\nURL: {result.url}\n Summary: {result.summary}\n"

            
            result = await Runner.run(follow_up_decision_agent, input=finding_text)
            
            console.print(Panel(f"[bold cyan]Follow-up Decision[/bold cyan]"))
            console.print(f"[yellow]Decision:[/yellow] {'More research needed' if result.final_output.should_follow_up else 'Research complete'}")
            console.print(f"[yellow]Reasoning:[/yellow] {result.final_output.reasoning}")

            if result.final_output.should_follow_up:
                console.print("\n[yellow] Follow-up Queries:[/yellow]")
                for i, query in enumerate(result.final_output.follow_up_queries, 1):
                    console.print(f"  {i}. {query}")

            return result.final_output

