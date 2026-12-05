-- ==============================================================================
-- DUNE ANALYTICS SQL QUERIES FOR DEFI & ON-CHAIN METRICS
-- Target Assets: Ethereum, Bitcoin (Wrapped), Solana, Stablecoins
-- Date Range: 2020-01-01 to Present
-- ==============================================================================

-- 1. Daily DEX Trading Volume & Liquidity Pool Swaps (Uniswap v2/v3 + Curve)
SELECT
    DATE_TRUNC('day', block_time) AS date,
    SUM(amount_usd) AS daily_dex_volume_usd,
    COUNT(DISTINCT tx_hash) AS daily_swap_count,
    COUNT(DISTINCT sender) AS unique_traders
FROM dex.trades
WHERE block_time >= TIMESTAMP '2020-01-01 00:00:00'
  AND amount_usd > 0
  AND amount_usd < 1000000000 -- Filter flashloan anomalies
GROUP BY 1
ORDER BY 1 ASC;

-- 2. Daily Lending Liquidation Volume (Aave v2/v3 + Compound v2/v3)
SELECT
    DATE_TRUNC('day', evt_block_time) AS date,
    SUM(liquidated_amount_usd) AS total_liquidation_volume_usd,
    COUNT(*) AS liquidation_events_count
FROM lending.liquidations
WHERE evt_block_time >= TIMESTAMP '2020-01-01 00:00:00'
GROUP BY 1
ORDER BY 1 ASC;

-- 3. Daily Stablecoin Supply & Netflows (USDT, USDC, DAI)
SELECT
    DATE_TRUNC('day', evt_block_time) AS date,
    SUM(CASE WHEN contract_address = 0xdac17f958d2ee523a2206206994597c13d831ec7 THEN value / 1e6 ELSE 0 END) AS usdt_volume,
    SUM(CASE WHEN contract_address = 0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48 THEN value / 1e6 ELSE 0 END) AS usdc_volume
FROM erc20_ethereum.evt_Transfer
WHERE evt_block_time >= TIMESTAMP '2020-01-01 00:00:00'
GROUP BY 1
ORDER BY 1 ASC;

-- 4. Whale Wallet Outflows & Accumulation Ratio (>100 ETH / >10 BTC Transfers)
SELECT
    DATE_TRUNC('day', block_time) AS date,
    COUNT(CASE WHEN value / 1e18 >= 100 THEN tx_hash END) AS whale_transfer_count,
    SUM(CASE WHEN value / 1e18 >= 100 THEN value / 1e18 ELSE 0 END) AS whale_volume_eth,
    COUNT(CASE WHEN value / 1e18 < 10 THEN tx_hash END) AS retail_transfer_count
FROM ethereum.transactions
WHERE block_time >= TIMESTAMP '2020-01-01 00:00:00'
  AND "to" IN (SELECT address FROM labels.cex_wallets) -- Transfers to centralized exchanges
GROUP BY 1
ORDER BY 1 ASC;
