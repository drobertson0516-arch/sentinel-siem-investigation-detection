# Detection Engineering & Validation

## Overview

This document describes the validation of the failed-authentication-followed-by-success detection developed for the simulated Northstar Financial Services SOC investigation.

The objective was to evaluate detection accuracy, event sequencing, threshold behavior, contextual risk indicators, and potential false-positive and false-negative scenarios.

## Detection Parameters

| Parameter | Configuration |
|---|---|
| Failure Threshold | 5 or more failed authentications |
| Detection Window | Rolling 15-minute lookback |
| Account Correlation | Same user principal name |
| Source Correlation | Same source IP address |
| Event Sequence | Failed authentications preceding a successful authentication |
| Contextual Indicators | Unmanaged device OR unusual geographic location |
| Normal Location | Orlando, US |

## Detection Improvement

The original detection grouped authentication events into fixed 15-minute intervals using the KQL bin() function.

This introduced a potential false-negative condition when failed authentication attempts and a subsequent successful authentication occurred across separate time boundaries.

The revised detection evaluates each successful authentication against failed attempts occurring during the preceding 15 minutes.

Additional improvements included:

- Configurable detection parameters.
- Authentication result values aligned with the synthetic dataset.
- Correlation by user and source IP.
- Device and location context evaluated on the successful authentication.
- Explicit handling of unknown device and location information.
- Calculation of the observed authentication sequence duration.

## Testing Methodology

The detection logic was evaluated using an equivalent Python implementation and synthetic authentication records.

The original incident sequence was reconstructed from the authentication evidence, and additional synthetic scenarios were generated to evaluate positive and negative detection conditions.

Expected results were compared against the actual Python detection outputs.

This validates the modeled detection logic rather than native KQL syntax, Microsoft Sentinel execution, or production performance.

## Detection Test Results

| ID | Test Scenario | Expected | Actual | Status |
|---|---|---|---|---|
| TC-01 | Original 11 failures followed by suspicious success | Alert | Alert | PASS |
| TC-02 | Exactly five failures followed by suspicious success | Alert | Alert | PASS |
| TC-03 | Four failures followed by suspicious success | No Alert | No Alert | PASS |
| TC-04 | Failed authentications without success | No Alert | No Alert | PASS |
| TC-05 | Failed attempts outside the detection window | No Alert | No Alert | PASS |
| TC-06 | Authentication activity crossing a fixed time boundary | Alert | Alert | PASS |
| TC-07 | Managed device in normal location | No Alert | No Alert | PASS |
| TC-08 | Failures and success from different source IPs | No Alert | No Alert | PASS |
| TC-09 | Additional failures after a qualifying success | Alert | Alert | PASS |
| TC-10 | Managed device in unusual location | Alert | Alert | PASS |
| TC-11 | Unmanaged device in normal location | Alert | Alert | PASS |
| TC-12 | Failures and success involving different accounts | No Alert | No Alert | PASS |

## Validation Summary

- Total test cases: 12
- Passed: 12
- Failed: 0
- Positive detection scenarios: 6
- Negative detection scenarios: 6
- Test pass rate: 100%

The pass rate applies only to the defined synthetic test cases and does not represent production detection accuracy.

## Original Incident Detection Result

| Field | Result |
|---|---|
| Affected Account | mlopez@northstarfinancial.com |
| Source IP | 45.83.64.19 |
| Failed Attempts | 11 |
| First Failed Attempt | 08:31:00 |
| Last Failed Attempt | 08:43:37 |
| Successful Authentication | 08:44:06 |
| Sequence Duration | 13 minutes, 6 seconds |
| Device Status | Unmanaged |
| Location Status | Unusual |
| Matching Detection Results | 1 |

## False-Positive Considerations

Potential legitimate causes of suspicious authentication patterns include:

- Corporate VPN usage.
- Approved employee travel.
- Repeated password-entry mistakes.
- Authorized temporary devices.
- Changes in corporate network infrastructure.

Additional identity and device context should be reviewed before concluding that an account has been compromised.

## Reproducing the Test Results

The automated Python test script is included in this repository.

[View Python Detection Test Script](test_detection.py)

To reproduce the validation results, run the following command from the repository root:

```bash
python analysis/test_detection.py
```

### Requirements

- Python 3
- No external packages required

### Verified Execution Results

- Tests executed: 12
- Tests passed: 12
- Tests failed: 0

The script uses Python's built-in unittest framework to evaluate positive and negative detection scenarios using reconstructed and generated synthetic authentication records.

This validates the modeled detection logic, not native KQL execution or production Microsoft Sentinel performance.

## Known Limitations

- Testing was performed using synthetic data.
- The Python implementation models the intended KQL detection logic.
- Native KQL execution has not been validated.
- The normal location is specific to the fictional investigation.
- The synthetic dataset does not distinguish individual authentication failure codes.
- Duplicate-event handling and large-scale query performance have not been evaluated.
- Distributed attacks involving multiple source IPs may not meet the current detection criteria.
- A production implementation would require additional schema validation, testing, and tuning.

## Conclusion

All 12 defined synthetic test scenarios produced the expected detection outcomes.

The validation demonstrated the benefit of replacing fixed time intervals with a rolling authentication lookback and evaluating contextual indicators on the successful authentication event.

The project illustrates an iterative detection engineering workflow:

Detection Design → Logic Review → Refinement → Testing → Documentation → Future Tuning

## Related Project Files

- [Detection Query](../queries/05-failed-then-success-detection.kql)
- [Synthetic Authentication Evidence](../logs/signin-logs.csv)
- [Investigation Notes](investigation-notes.md)
- [Incident Report](../report/siem-incident-report.pdf)
- [Project Overview](../README.md)
