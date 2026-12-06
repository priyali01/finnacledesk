"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims (empty: no inputs allowed)."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the authenticated employee's expense claims.

    Takes no input. Returns a JSON array of the employee's expense claims, newest first
    (ordered by expense_date descending). Each claim has these fields:
    - claim_id: the claim identifier (e.g. "EXP-0033")
    - employee_id: the employee who made the claim (e.g. "E017")
    - expense_date: date of the expense in YYYY-MM-DD format
    - vendor: where the expense was incurred
    - category: expense type (e.g. "meal", "local_conveyance", "client_entertainment")
    - amount: expense amount in rupees (integer)
    - status: approval status ("pending" or "approved")
    - decided_by: who approved it, or null if still pending
    - submitted_on: submission date in YYYY-MM-DD format
    """
    # Step 3: Security check - read and validate asker identity
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("No asker identity provided")
    logger.info("get_my_expense_claims called by %s", asker_id)

    # Step 4: Load and filter expense claims data
    claims = []
    with open("data/expense_claims.csv", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        claims = [row for row in reader if row["employee_id"] == asker_id]

    # Step 5: Sort claims newest first (by expense_date desc, then submitted_on desc)
    claims.sort(key=lambda c: (c["expense_date"], c["submitted_on"]), reverse=True)

    # Step 6: Transform claims for JSON output
    for claim in claims:
        # Convert empty decided_by to None for JSON null
        if claim["decided_by"] == "":
            claim["decided_by"] = None
        # Convert amount to integer
        claim["amount"] = int(claim["amount"])

    # Step 7: Return JSON string
    return json.dumps(claims, ensure_ascii=False)

