using FinancialIQ.Api.Application.Abstract;
using FinancialIQ.Api.Application.Constants;
using FinancialIQ.Api.Application.Results;
using FinancialIQ.Api.Domain.Dtos;
using Microsoft.AspNetCore.Mvc;

namespace FinancialIQ.Api.Controllers;

// the ProducesResponseType attributes only describe the answers for the OpenAPI document
// (contracts/openapi/financial-iq-service.yaml); they do not change what an action returns
[Route("api/financial-iq")]
[ApiController]
public class FinancialIqResultsController : ControllerBase
{
    // CQRS-lite: writes go to the command service, reads to the query service
    private readonly IFinancialIqCommandService _commands;
    private readonly IFinancialIqQueryService _queries;

    public FinancialIqResultsController(IFinancialIqCommandService commands, IFinancialIqQueryService queries)
    {
        _commands = commands;
        _queries = queries;
    }

    // Command — calculates and saves the score
    // Headers (both optional, both only matter when Kafka is on): X-Correlation-ID goes into the Kafka event;
    // X-Source-Event-Id = the finance.profile.updated.v1 event of the profile save being scored (idempotency key
    // shared with that event, so the REST call and the event score the save once)
    [HttpPost("calculate")]
    [ProducesResponseType<SuccessDataResult<FinancialIqResultResponse>>(StatusCodes.Status200OK)]
    [ProducesResponseType<ErrorResult>(StatusCodes.Status400BadRequest)]
    public async Task<IActionResult> Calculate(
        CalculateRequest request,
        [FromHeader(Name = "X-Correlation-ID")] string? correlationId,
        [FromHeader(Name = "X-Source-Event-Id")] Guid? sourceEventId)
    {
        var result = await _commands.CalculateAsync(request, correlationId, sourceEventId);

        if (!result.Success)
            return BadRequest(result);

        return Ok(result);
    }

    // Query — debt payoff schedule (recursive CTE); computes, stores nothing. Called by Finance Profile with the
    // profile's debt and installment; not routed by the gateway (its IQ route is GET /{userId}/... only)
    [HttpPost("debt-payoff")]
    [ProducesResponseType<SuccessDataResult<DebtPayoffResponse>>(StatusCodes.Status200OK)]
    [ProducesResponseType<ErrorResult>(StatusCodes.Status400BadRequest)]
    public async Task<IActionResult> DebtPayoff(DebtPayoffRequest request)
    {
        var result = await _queries.GetDebtPayoffAsync(request);

        if (!result.Success)
            return BadRequest(result);

        return Ok(result);
    }

    // Query — the IQ rule table: every scoring version with its rules (thresholds, points, warnings, special rules).
    // The same for every user; the gateway routes it to any logged-in user
    [HttpGet("scoring-rules")]
    [ProducesResponseType<SuccessDataResult<List<ScoringRulesResponse>>>(StatusCodes.Status200OK)]
    public async Task<IActionResult> GetScoringRules()
        => Ok(await _queries.GetScoringRulesAsync());

    // Query — one version ("v1", "v2") or "current" (the active one)
    [HttpGet("scoring-rules/{version}")]
    [ProducesResponseType<SuccessDataResult<ScoringRulesResponse>>(StatusCodes.Status200OK)]
    [ProducesResponseType<ErrorResult>(StatusCodes.Status404NotFound)]
    public async Task<IActionResult> GetScoringRules(string version)
    {
        var result = await _queries.GetScoringRulesAsync(version);

        if (!result.Success)
            return NotFound(result);

        return Ok(result);
    }

    // Query — only reads the latest saved result
    [HttpGet("{userId}/latest")]
    [ProducesResponseType<SuccessDataResult<FinancialIqResultResponse>>(StatusCodes.Status200OK)]
    [ProducesResponseType<ErrorResult>(StatusCodes.Status404NotFound)]
    [ProducesResponseType<ErrorResult>(StatusCodes.Status400BadRequest)]
    public async Task<IActionResult> GetLatest(string userId)
    {
        var result = await _queries.GetLatestAsync(userId);

        if (!result.Success)
            return result.Message == Messages.FinancialIqResultNotFound
                ? NotFound(result)
                : BadRequest(result);

        return Ok(result);
    }

    // Query — score history for a trend chart, oldest first
    [HttpGet("{userId}/history")]
    [ProducesResponseType<SuccessDataResult<List<IqTrendPointResponse>>>(StatusCodes.Status200OK)]
    [ProducesResponseType<ErrorResult>(StatusCodes.Status404NotFound)]
    [ProducesResponseType<ErrorResult>(StatusCodes.Status400BadRequest)]
    public async Task<IActionResult> GetHistory(string userId, [FromQuery] int take = 12)
    {
        var result = await _queries.GetHistoryAsync(userId, take);

        if (!result.Success)
            return result.Message == Messages.FinancialIqHistoryNotFound
                ? NotFound(result)
                : BadRequest(result);

        return Ok(result);
    }
}