// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {Anteile} from "../src/Anteile.sol";

contract AnteileTest {
    // Independent long multiplication/division. At every step, for the current
    // binary prefix p, p*bps = 10_000*quotient + residue and residue < 10_000.
    function bitwiseOracle(uint256 total, uint256 bps) private pure returns (uint256 quotient) {
        uint256 residue;
        for (uint256 i = 256; i > 0; --i) {
            uint256 bitValue = (total >> (i - 1)) & 1;
            uint256 small = 2 * residue + bitValue * bps;
            quotient = 2 * quotient + small / 10_000;
            residue = small % 10_000;
        }
    }

    function assertSplit(uint256 total, uint256 bps) private pure {
        (uint256 share, uint256 rest) = Anteile.split(total, bps);
        assert(share == bitwiseOracle(total, bps));
        assert(share <= total);
        assert(rest == total - share);
        assert(share + rest == total);
    }

    function testFuzz_split(uint256 total, uint16 seed) public pure {
        assertSplit(total, uint256(seed) % 10_001);
    }

    function test_limits() public pure {
        uint256 high = type(uint256).max;
        uint256[9] memory amounts = [uint256(0), 1, 9999, 10000, 10001, 1 << 128, 1 << 255, high - 1, high];
        uint256[7] memory rates = [uint256(0), 1, 4999, 5000, 5001, 9999, 10000];
        for (uint256 i; i < amounts.length; ++i) {
            for (uint256 j; j < rates.length; ++j) {
                assertSplit(amounts[i], rates[j]);
            }
        }
    }

    function callSplit(uint256 total, uint256 bps) external pure returns (uint256, uint256) {
        return Anteile.split(total, bps);
    }

    function test_invalid_basis_points() public view {
        uint256[3] memory bad = [uint256(10001), 65535, type(uint256).max];
        for (uint256 i; i < bad.length; ++i) {
            try this.callSplit(type(uint256).max, bad[i]) returns (uint256, uint256) {
                assert(false);
            } catch (bytes memory data) {
                assert(keccak256(data) == keccak256(abi.encodeWithSelector(Anteile.InvalidBasisPoints.selector, bad[i])));
            }
        }
    }
}
