// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @notice Splits a whole amount into a rounded-down basis-point share and its complement.
library Anteile {
    uint256 internal constant BASIS = 10_000;

    error InvalidBasisPoints(uint256 bps);

    function split(uint256 total, uint256 bps)
        internal
        pure
        returns (uint256 share, uint256 rest)
    {
        if (bps > BASIS) revert InvalidBasisPoints(bps);

        uint256 blocks = total / BASIS;
        uint256 tail = total % BASIS;
        share = blocks * bps + (tail * bps) / BASIS;
        rest = total - share;
    }
}
