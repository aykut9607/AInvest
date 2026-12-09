using FinanceProfile.Api.Application.Abstract;
using FinanceProfile.Api.Application.Constants;
using FinanceProfile.Api.Application.Results;
using FinanceProfile.Api.Domain.Entities;
using FinanceProfile.Api.DTOs;
using Microsoft.AspNetCore.Mvc;

namespace FinanceProfile.Api.Controllers;

// the ProducesResponseType attributes only describe the answers for the OpenAPI document
// (contracts/openapi/finance-profile-service.yaml); they do not change what an action returns
[Route("api/[controller]")]
[ApiController]
public class ProfilesController : ControllerBase
{
    private readonly IFinancialProfileService _financialProfileService;

    public ProfilesController(IFinancialProfileService financialProfileService)
    {
        _financialProfileService = financialProfileService;
    }

    [HttpGet]
    [ProducesResponseType<SuccessDataResult<List<FinancialProfileResponse>>>(StatusCodes.Status200OK)]
    public async Task<IActionResult> GetAll()
    {
        var result = await _financialProfileService.GetAllAsync();

        if (!result.Success)
        {
            return BadRequest(result);
        }

        return Ok(result);
    }

    [HttpGet("{userId}")]
    [ProducesResponseType<SuccessDataResult<FinancialProfileResponse>>(StatusCodes.Status200OK)]
    [ProducesResponseType<ErrorResult>(StatusCodes.Status404NotFound)]
    public async Task <IActionResult> GetByUserId(string userId)
    {
      var result = await _financialProfileService.GetByUserIdAsync(userId);
      if(!result.Success)
      {
        return NotFound(result);
      }
      return Ok(result);

    }

    [HttpPut("{userId}")]
    [ProducesResponseType<SuccessResult>(StatusCodes.Status200OK)]
    [ProducesResponseType<ErrorResult>(StatusCodes.Status400BadRequest)]
    public async Task<IActionResult> Upsert(string userId,UpsertFinancialProfileRequest request)
    {
        var result = await _financialProfileService.UpsertAsync(userId, request);

        if (!result.Success)
        {
            return BadRequest(result);
        }

        return Ok(result);
    }

    [HttpDelete("{userId}")]
    [ProducesResponseType<SuccessResult>(StatusCodes.Status200OK)]
    [ProducesResponseType<ErrorResult>(StatusCodes.Status404NotFound)]
    public async Task<IActionResult> Delete(string userId)
    {
        var result = await _financialProfileService.DeleteAsync(userId);

        if (!result.Success)
        {
            return NotFound(result);
        }

        return Ok(result);
    }

    [HttpPost("{userId}/calculate-iq")]
    [ProducesResponseType<SuccessDataResult<FinancialIqCalculateResponse>>(StatusCodes.Status200OK)]
    [ProducesResponseType<ErrorResult>(StatusCodes.Status404NotFound)]
    [ProducesResponseType<ErrorResult>(StatusCodes.Status502BadGateway)]
    public async Task<IActionResult> CalculateIq(string userId)
    {
        var result = await _financialProfileService.CalculateIqAsync(userId);

        if (!result.Success)
        {
            // missing profile is the caller's problem (404); anything else failed in the IQ service (502 Bad Gateway)
            return result.Message == Messages.FinancialProfileNotFound
                ? NotFound(result)
                : StatusCode(StatusCodes.Status502BadGateway, result);
        }

        return Ok(result);
    }

    // how many months until the profile's debt is paid, month by month (recursive CTE in the IQ service).
    // ?monthlyInterestRate=0.03 overrides the default 3.5% a month. Reached through the gateway's sameUser route
    [HttpGet("{userId}/debt-payoff")]
    // data = IQ's payoff answer as it is (IQ owns its shape: paidOff, months, totals, schedule)
    [ProducesResponseType<SuccessDataResult<System.Text.Json.JsonElement?>>(StatusCodes.Status200OK)]
    [ProducesResponseType<ErrorResult>(StatusCodes.Status400BadRequest)]
    [ProducesResponseType<ErrorResult>(StatusCodes.Status404NotFound)]
    [ProducesResponseType<ErrorResult>(StatusCodes.Status502BadGateway)]
    public async Task<IActionResult> DebtPayoff(string userId, [FromQuery] decimal? monthlyInterestRate)
    {
        var result = await _financialProfileService.GetDebtPayoffAsync(userId, monthlyInterestRate);

        if (!result.Success)
        {
            if (result.Message == Messages.FinancialProfileNotFound) return NotFound(result);
            if (result.Message == Messages.InvalidMonthlyInterestRate) return BadRequest(result);
            return StatusCode(StatusCodes.Status502BadGateway, result);
        }

        return Ok(result);
    }
}