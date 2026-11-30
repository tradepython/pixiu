[comment]: <> (![alt pixiu-icon]&#40;pixiu-128x128-8bit.png&#41;)

<p align="center">
<img width="128" height="128" src="https://raw.githubusercontent.com/tradepython/pixiu/main/pixiu-128x128-8bit.png">
</p>
<p align="center" style="font-size:xx-small;">PiXiu - A Chinese mythological creature that brings fortune to people.</p>


PiXiu
======
A trading backtesting tool similar to MT4/MT5.

It has a standard set of API definitions, and backtesting code written using these APIs can be run on www.TradePython.com without changes.

Install
=======
```
pip install pixiu
```
If you have problems installing TA-Lib, please refer to https://github.com/mrjbq7/ta-lib



How to use
=======
Parameters :

    -c/--testconfig         test config
    -n/--testname           test name (in the test configuration file)
    -s/--scriptpath         script file
    -o/--logpath            log file
    -p/--printlogtype       print log type
    -m/--multiprocessing    multiprocessing mode
    -r/--compare            compare with the tags list
    -t/--tag                tag
    -l/--datafile           data file name
    -g/--graph              open tester live chart at a URL, for example http://127.0.0.1:8051
    --chart-report PATH     override the offline HTML path or enable export in --fast (directory for multiple tests)
    --report-template ID   offline template: review (default), compact, starter-review, or a user template
    --report-template-dir PATH  override ~/.pixiu/report-templates/
    --report-layout PATH   choose the initial JSON display layout
    --no-chart-report      explicitly disable offline export
    --fast                  fast local test profile; disables Explain, heavy chart replay and offline HTML by default
    --explain               explain collection mode: auto, on, or off
    --max-tick              override tick_max_index for quick smoke tests

    Basic

    pixiu -c pixiu_sample.json -n testUSDCHF_TP -s pixiu_sample.py
    pixiu -c pixiu_sample.json -n testUSDCHF_TP -s pixiu_sample.py
    pixiu -c pixiu_sample.json -n testUSDCHF -s pixiu_sample2.py -o log.txt

    Fast local smoke test

    pixiu test -c pixiu_sample.json -n testUSDCHF -s pixiu_sample2.py --fast --max-tick 500

    Fast test with explain enabled

    pixiu test -c pixiu_sample.json -n testUSDCHF -s pixiu_sample2.py --fast --explain on

    Compare multiple strategies

    pixiu -c pixiu.json -n testAUDUSD_A testGBPUSD_A testNZDUSD_A testEURUSD_A testUSDCHF_A testUSDJPY_A testUSDCAD_A -s ../strategies/strategy_v1.py -p report -t strategy-v1 -l strategy_compare.json
    pixiu -c pixiu.json -n testAUDUSD_A testGBPUSD_A testNZDUSD_A testEURUSD_A testUSDCHF_A testUSDJPY_A testUSDCAD_A -s ../strategies/strategy_v2.py -p report -t strategy-v2 -l strategy_compare.json
    pixiu -c pixiu.json -n testAUDUSD_A testGBPUSD_A testNZDUSD_A testEURUSD_A testUSDCHF_A testUSDJPY_A testUSDCAD_A -s ../strategies/strategy_v3.py -p report -t strategy-v3 -l strategy_compare.json

    pixiu -c pixiu.json -n testAUDUSD_A testGBPUSD_A testNZDUSD_A testEURUSD_A testUSDCHF_A testUSDJPY_A testUSDCAD_A -t strategy-v1 -r strategy-v2 strategy-v3 -l strategy_compare.json

    Output:
    +----+--------------------------------------+---------------------+---------------------+---------------------+---------------------+---------------------+---------------------+---------------------+--------------------+
    |    |                                      | testAUDUSD_A | testGBPUSD_A | testNZDUSD_A | testEURUSD_A | testUSDCHF_A | testUSDJPY_A | testUSDCAD_A | Total/Avg          |
    +----+--------------------------------------+---------------------+---------------------+---------------------+---------------------+---------------------+---------------------+---------------------+--------------------+
    | 1  | Init Balance(2.10.0)                 | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 35000.0 / 5000.0   |
    | 1  | Init Balance(2.10.1)                 | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 35000.0 / 5000.0   |
    | 1  | Init Balance(2.10.2)                 | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 5000.0              | 35000.0 / 5000.0   |
    ...
    | 7  | Balance(2.10.0)                      | 4988.31             | 5064.61             | 5041.77             | 5071.6              | 4994.96             | 4996.97             | 4996.94             | 35155.16 / 5022.17 |
    | 7  | Balance(2.10.1)                      | 5003.42 ↑           | 5061.26 ↓           | 5000.58 ↓           | 4965.65 ↓           | 5009.12 ↑           | 5033.44 ↑           | 4931.17 ↓           | 35004.64 / 5000.66 |
    | 7  | Balance(2.10.2)                      | 4981.59 ↓           | 5076.74 ↑           | 5000.58 ↓           | 4985.02 ↓           | 5023.02 ↑           | 5029.35 ↑           | 4965.34 ↓           | 35061.64 / 5008.81 |
    | 8  | Total Net Profit(2.10.0)             | -11.69              | 64.61               | 41.77               | 71.6                | -5.05               | -3.02               | -3.05               | 155.17 / 22.17     |
    | 8  | Total Net Profit(2.10.1)             | 3.42 ↑              | 61.26 ↓             | 0.58 ↓              | -34.35 ↓            | 9.14 ↑              | 33.44 ↑             | -68.84 ↓            | 4.65 / 0.66        |
    | 8  | Total Net Profit(2.10.2)             | -18.41 ↓            | 76.74 ↑             | 0.58 ↓              | -14.98 ↓            | 23.04 ↑             | 29.35 ↑             | -34.68 ↓            | 61.64 / 8.81       |
    | 9  | Total Net Profit Rate(2.10.0)        | -0.23 %             | 1.29 %              | 0.84 %              | 1.43 %              | -0.1 %              | -0.06 %             | -0.06 %             | 3.11 % / 0.44 %    |
    | 9  | Total Net Profit Rate(2.10.1)        | 0.07 % ↑            | 1.23 % ↓            | 0.01 % ↓            | -0.69 % ↓           | 0.18 % ↑            | 0.67 % ↑            | -1.38 % ↓           | 0.09 % / 0.01 %    |
    | 9  | Total Net Profit Rate(2.10.2)        | -0.37 % ↓           | 1.53 % ↑            | 0.01 % ↓            | -0.3 % ↓            | 0.46 % ↑            | 0.59 % ↑            | -0.69 % ↓           | 1.23 % / 0.18 %    |
    ...

    pixiu -c pixiu.json -n testUSDCAD_A -t strategy-v1 -r strategy-v2 strategy-v3 -l strategy_compare.json
    Output:
    +----+--------------------------------------+---------------------+-------------------+
    |    |                                      | testUSDCAD_A | Total/Avg         |
    +----+--------------------------------------+---------------------+-------------------+
    | 1  | Init Balance(2.10.0)                 | 5000.0              | 5000.0 / 5000.0   |
    | 1  | Init Balance(2.10.1)                 | 5000.0              | 5000.0 / 5000.0   |
    | 1  | Init Balance(2.10.2)                 | 5000.0              | 5000.0 / 5000.0   |
    ...
    | 7  | Balance(2.10.0)                      | 4996.94             | 4996.94 / 4996.94 |
    | 7  | Balance(2.10.1)                      | 4931.17 ↓           | 4931.17 / 4931.17 |
    | 7  | Balance(2.10.2)                      | 4965.34 ↓           | 4965.34 / 4965.34 |
    | 8  | Total Net Profit(2.10.0)             | -3.05               | -3.05 / -3.05     |
    | 8  | Total Net Profit(2.10.1)             | -68.84 ↓            | -68.84 / -68.84   |
    | 8  | Total Net Profit(2.10.2)             | -34.68 ↓            | -34.68 / -34.68   |
    | 9  | Total Net Profit Rate(2.10.0)        | -0.06 %             | -0.06 % / -0.06 % |
    | 9  | Total Net Profit Rate(2.10.1)        | -1.38 % ↓           | -1.38 % / -1.38 % |
    | 9  | Total Net Profit Rate(2.10.2)        | -0.69 % ↓           | -0.69 % / -0.69 % |
    ...


Offline backtest reports
===============================
Normal `pixiu test` runs with an EA write a standalone HTML report under
`pxdata/reports/<run_id>/index.html`, relative to the working directory. Open the path printed
in the terminal; Pixiu does not open the offline report automatically. When a command runs
multiple tests, the index compares them and links to their individual reports.

Use `--chart-report PATH` to change the destination or opt in when using `--fast`. Use
`--no-chart-report` to skip HTML export. Optimizer candidates and historical comparisons
do not generate new HTML. Live charts (`-g`) are independent and still open automatically.
The primary price chart stays on top. Use `Hide` and `Chart panels` to toggle other panes, or drag
a pane's header handle to reorder it. The handle also works with the Up and Down keys.
The `Theme` menu next to `Layout` changes colors without altering the chart layout (default: Graphite).
Use its last
item to import a [theme palette](samples/report_theme_ocean_copper.json) or a layout JSON file.
Successful imports remain in the menu when the browser allows local storage for the report.
Use `Language` to switch from the default English to Simplified Chinese. Additional JSON language
files go under `~/.pixiu/report-locales/` and appear the next time you export. Hover over any panel to
see the values at that time. The browser restores the report's theme, language and panel visibility
and order on reopening if local storage is available.
`Save display as default` uses those settings for reports opened for the first time in the same browser.
A report's own saved settings always take priority.
See the [offline report protocol (Chinese)](docs/backtest-report-protocol.zh.md) for templates and layouts.

EA runtime version requirements
===============================
An EA can optionally declare its required Pixiu version in the existing source header:

```python
###[name]=ExampleEA
###[version]=1.2.0
###[requires_pixiu]=>=0.183.0,<0.184.0

def PX_InitScriptSettings():
    return {"params": {}, "charts": {}}
```

Keep metadata lines consecutive at the very beginning of the file. The shared loader checks
the requirement before executing EA initialization code; undeclared legacy EAs retain their
existing behavior. No duplicate field is needed in `PX_InitScriptSettings()`. Invalid,
unsatisfied, or unverifiable explicit requirements raise `EACompatibilityError`.
Older runtimes without this feature may ignore the header. See
[EA runtime requirements](docs/ea-runtime-requirements.md) for version ranges, library checks,
prerelease rules, and host integration.

Manual intervention protocol draft
=================================
The [manual intervention and replay protocol (Chinese)](docs/manual-intervention-protocol.zh.md)
specifies shared local/server controls, guarded takeover and approval, legacy EA compatibility,
and replayable operations, including a hedged-position walkthrough. It also defines optional
declarative EA UI and execution auditing independent of Explain/Fast settings. These are proposed interfaces,
not currently implemented CLI, chart-server, or EA capabilities.

AI analysis protocol draft
=================================
The [AI market analysis protocol (Chinese)](docs/ai-analysis-protocol.zh.md) describes local/server
report scheduling, asynchronous EA-initiated requests, structured EA inputs, point-in-time visibility,
archived replay, and audit evidence.
It separates analysis data from manual control permissions while sharing audit and replay infrastructure.
This is a design draft, not an implemented scheduler, provider integration, or EA query API.

Test configuration file format
=======
JSON format:

```json
{
 "accounts": {
    "default": {
      "balance": 10000.0,
      "equity": 10000.0,
      "margin": 0,
      "free_margin": 10000.0,
      "credit": 0.0,
      "profit": 0.0,
      "margin_level": 0,
      "leverage": 100,
      "currency": "USD",
      "free_margin_mode": 0,
      "stop_out_level": 0,
      "stop_out_mode": 0,
      "company": "TradePython.com",
      "name": "PXTester",
      "number": "000",
      "server": "PXTester",
      "trade_mode": 0,
      "limit_orders": 500,
      "margin_so_mode": 0,
      "trade_allowed": true,
      "trade_expert": 1,
      "margin_so_call": 0.0,
      "margin_so_so": 0.0,
      "commission": 0.0
    }
  },
  "symbols": {
    "USDCHF": {
      "symbol": "USDCHF",
      "spread": 2,
      "digits": 5,
      "stop_level": 0,
      "volume_min": 0.01,
      "trade_contract_size": 100000,
      "point": 0.00001,
      "currency_profit": "CHF",
      "currency_base": "USD",
      "currency_margin": "USD"
    }
  },
  "tests": {
    "testUSDCHF": {
      "symbol": "USDCHF",
      "tick_data": "usdchf_m1_20210315-0415.csv",
      "start_time": "2021-03-15",
      "end_time": "2021-04-16",
      "max_tick": 100,
      "balance": 10000,
      "leverage": 100,
      "currency": "USD",
      "account": "default",
      "spread_point": 15
    },
    "testUSDCHF_TP": {
      "symbol": "USDCHF",
      "tick_data": {
         "channel": "tradepython.com",
         "api_token": "YOUR-API-TOKEN",
         "source": "12345678@PixiuServer01",
         "format": "json",
         "period": 30,
         "timeframe": "m1"
      },
      "max_tick": 100,
      "balance": 10000,
      "leverage": 100,
      "currency": "USD",
      "account": "default",
      "spread_point": 15
    },
    "testUSDCHF_TP2": {
      "symbol": "USDCHF",
      "tick_data": {
         "channel": "tradepython.com",
         "api_token": "YOUR-API-TOKEN",
         "source": {"type": "public", "name": "sample-public-feed"},
         "format": "json",
         "period": 30,
         "start_time": "2021-03-15",
         "end_time": "2021-04-16",
         "timeframe": "m1"
      },
      "start_time": "2021-03-15",
      "end_time": "2021-04-16",
      "max_tick": 100,
      "balance": 10000,
      "leverage": 100,
      "currency": "USD",
      "account": "default",
      "spread_point": 15
    }
  }
}
```

Testing with csv files:

    symbol: product
    tick_data: tick data data file
    start_time: start time
    end_time: end time
    max_tick: the maximum number of ticks to test, which can reduce the test time
    balance: initial capital of the test account
    leverage: leverage of the test account
    account: the name of the test account (in the test profile accounts)
    spread_point: spread

```json
"testUSDCHF": {
  "symbol": "USDCHF",
  "tick_data": "usdchf_m1_20210315-0415.csv",
  "start_time": "2021-03-15",
  "end_time": "2021-04-16",
  "max_tick": 100,
  "balance": 10000,
  "leverage": 100,
  "currency": "USD",
  "account": "default",
  "spread_point": 15
}
```

Test with tradepython data test

    source: Data account
      account@account-server
      Example:
          12345678@PixiuServer01
      or: {"type": "public", "name": "sample-public-feed"}
      type: public or private
      name: Account name

    period: data period (days)
      Example:
          30 - the last 30 days of data

    timeframe: time frame, the following values
        s1 - 1 second
        m1 - 1 minute
        m5 - 1 minute
        m15 - 15 minutes
        m30 - 30 minutes
        h1 - 1 hour
        h4 - 1 hour
        d1 - 1 day
        w1 - 1 week
        mn1 - 1 month

```json
"testUSDCHF_TP": {
   ...
  "tick_data": {
     "channel": "tradepython.com",
     "api_token": "YOUR-API-TOKEN",
     "source": "account@account-server",
     "format": "json",
     "period": 30,
     "timeframe": "m1"
  },
  ...
}
```

Cross-currency conversion
=======

When the trading symbol profit or margin currency differs from the account currency, Pixiu can convert profit and margin into the account currency during testing.

Enable dynamic conversion with `currency_conversion_settings`:

```json
{
  "tests": {
    "testEURGBP_USD": {
      "symbol": "EURGBP",
      "account": "default",
      "currency": "USD",
      "tick_data": {
        "channel": "tradepython.com",
        "api_token": "YOUR-API-TOKEN",
        "source": {"type": "public", "name": "sample-public-feed"},
        "format": "json",
        "period": 30,
        "timeframe": "m1"
      },
      "currency_conversion_settings": {
        "mode": "dynamic",
        "auto_download": true,
        "download_policy": "before_test",
        "path_policy": "direct_then_usd",
        "missing_rate": "download_then_error",
        "time_alignment": "latest_before_or_at_tick",
        "price_mode": "bid_ask",
        "fallback_enabled": false
      }
    }
  }
}
```

Supported first-version behavior:

    mode: dynamic
      Use conversion symbol tick data.

    auto_download: true
      PXTester attempts to load missing conversion symbols from the same tick_data channel before the backtest loop starts.

    download_policy: before_test
      Conversion data is prepared before the test starts. Pixiu does not download data during the tick loop.

    path_policy: direct_then_usd
      Pixiu first tries the direct or inverse conversion pair. If it is unavailable and neither currency is USD, Pixiu uses a USD bridge.

    time_alignment: latest_before_or_at_tick
      Use the latest conversion tick whose time is less than or equal to the current test tick.

Examples:

    GBP -> JPY:
      Prefer GBPJPY.
      If GBPJPY is unavailable, use GBPUSD + USDJPY.

    GBP -> USD:
      Prefer GBPUSD.
      If GBPUSD is unavailable, use USDGBP.

You can explicitly configure conversion sources with `currency_conversions`:

```json
{
  "currency_conversions": {
    "GBPUSD": {
      "source": "symbol",
      "symbol": "GBPUSD",
      "price": "bid_ask",
      "fallback": {
        "bid": 1.2500,
        "ask": 1.2502
      }
    },
    "USDJPY": {
      "source": "symbol",
      "symbol": "USDJPY",
      "price": "bid_ask"
    },
    "GBPJPY": {
      "source": "symbol",
      "symbol": "GBPJPY",
      "price": "bid_ask"
    }
  }
}
```

For a full development note, see `CROSS_CURRENCY.md`.

Script Samples
=======
1. Buy or sell a product
   ```python
    errid, order_uid = Buy(volume=volume, price=Ask())
    errid, order_uid = Sell(volume=0.01, price=Bid())
   ```

2. Modify an order
   ```python
    errid, order_uid = ModifyOrder(order_uid, stop_loss=stop_loss, take_profit=take_profit)
   ```

3. Close an order
   ```python
    errid, order_uid = CloseOrder(order_uid, price=Ask(), volume=volume)
   ```

4. Get the current open order UIDs
   ```python
    uids = GetOpenedOrderUIDs()
    for uid in uids:
        o = GetOrder(uid)
   ```


API
=======

```python
AccountEquity(self)
   Returns the equity.

           Returns:
                   The account equity.

AccountFreeMargin(self)
   Returns the free margin.

           Returns:
                   The free margin.

CalcProfit(order_type, symbol, volume, open_price, close_price) -> float
   Calculates hypothetical order profit in the current account currency.

           Parameters:
                   order_type: Order direction. Supported values are OrderCommand.BUY and OrderCommand.SELL.
                   symbol (str): Symbol name. If None returns current symbol.
                   volume (float): Number of lots.
                   open_price (float): Hypothetical open price.
                   close_price (float): Hypothetical close price.

           Returns:
                   Profit in account currency. Positive means profit, negative means loss.

OrderCalcProfit(order_type, symbol, volume, open_price, close_price) -> float
   MT5-style alias of CalcProfit.

CalcMargin(order_type, symbol, volume, price) -> float
   Calculates hypothetical order margin in the current account currency.

           Parameters:
                   order_type: Order direction. Supported values are OrderCommand.BUY and OrderCommand.SELL.
                   symbol (str): Symbol name. If None returns current symbol.
                   volume (float): Number of lots.
                   price (float): Hypothetical open price.

           Returns:
                   Margin in account currency.

OrderCalcMargin(order_type, symbol, volume, price) -> float
   MT5-style alias of CalcMargin.

TickValue(symbol=None, order_type=OrderCommand.BUY, price=None) -> float
   Returns the account-currency value of one tick for one lot.

           Parameters:
                   symbol (str): Symbol name. If None returns current symbol.
                   order_type: Order direction used for the estimate.
                   price (float): Reference price. If None, uses current market price.

           Returns:
                   One-tick value for one lot in account currency.

PipValue(symbol=None, order_type=OrderCommand.BUY, price=None) -> float
   Returns the account-currency value of one pip for one lot.

           Parameters:
                   symbol (str): Symbol name. If None returns current symbol.
                   order_type: Order direction used for the estimate.
                   price (float): Reference price. If None, uses current market price.

           Returns:
                   One-pip value for one lot in account currency.

Ask(self, shift=0, symbol=None) -> float
   Returns Ask price value for the default symbol with default timeframe and shift.

           Parameters:
                   shift (int): Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).
                   symbol (str): The symbol name.
                           If None returns current symbol.

           Returns:
                   Ask price.

Bid(self, shift=0, symbol=None) -> float
   Returns Bid price value for the default symbol with default timeframe and shift.

           Parameters:
                   shift (int): Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).
                   symbol (str): The symbol name.
                           If None returns current symbol.

           Returns:
                   Bid price.

Buy(self, volume: float, type=0, price=None, stop_loss=None, take_profit=None, magic_number=None, symbol=None, slippage=None, arrow_color=None, expiration=None, tags=None) -> tuple[ErrorID, OrderResult]
   Open a long order.

           Parameters:
                   volume (float): Number of lots.
                   type (OrderType): Order type.
                   price (float): Order price. If price is None, price = Ask().
                   stop_loss (float): Stop loss price.
                   take_profit (float): Take profit price.
                   magic_number (float): Order magic number.
                   symbol (float): Symbol for trading.
                   slippage (float): Maximum price slippage for trading.
                   arrow_color (float): Color of the opening arrow on the MT4/5 chart.
                   expiration (float): Order expiration time (for pending order only)
                   tags (dict): Order tags

           Returns:
                   ErrorID: If 0 success.
                   OrderResult: The order result.


Sell(self, volume: float, type=0, price=None, stop_loss=None, take_profit=None, magic_number=None, symbol=None, slippage=None, arrow_color=None, expiration=None, tags=None) -> tuple[ErrorID, OrderResult]
   Open a short order.

           Parameters:
                   volume (float): Number of lots.
                   type (OrderType): Order type.
                   price (float): Order price. If price is None, price = Bid().
                   stop_loss (float): Stop loss price.
                   take_profit (float): Take profit price.
                   magic_number (float): Order magic number.
                   symbol (float): Symbol for trading.
                   slippage (float): Maximum price slippage for trading.
                   arrow_color (float): Color of the opening arrow on the MT4/5 chart.
                   expiration (float): Order expiration time (for pending order only)
                   tags (dict): Order tags

           Returns:
                   ErrorID: If 0 success.
                   OrderResult: The order result.


ModifyOrder(self, uid, price=None, stop_loss=None, take_profit=None, arrow_color=None, expiration=None, tags=None) -> tuple[ErrorID, OrderResult]
   Modify a order.

           Parameters:
                   uid : The order UID.
                   price (float): New open price. (for pending order only)
                   stop_loss (float): New stop loss price.
                   take_profit (float): New take profit price.
                   arrow_color (float): New color of the opening arrow on the MT4/5 chart.
                   expiration (float): New order expiration time (for pending order only)
                   tags (dict): Order tags
           Returns:
                   ErrorID: If 0 success.
                   OrderResult: The order result.

UpdateOrderTags(self, uid, tags=None, patch=None, merge=True, remove_keys=None, expected_tag_ver=None) -> tuple[ErrorID, dict]
   Update only the tags of an existing order.

           This API is intended for strategy metadata, such as the manager that
           created or currently owns an order. It does not send a broker modify
           command and does not change trading fields such as volume, open price,
           stop loss, take profit, or order status.

           Parameters:
                   uid : The order UID.
                   tags (dict): Tags to write. When merge is True, these values
                           are merged into existing tags. When merge is False,
                           they replace existing tags.
                   patch (dict): Tags to merge into existing tags. Useful when
                           the caller wants to express a partial update.
                   merge (bool): If True, merge tags/patch into current tags.
                           If False, replace current tags with tags, or patch
                           when tags is None.
                   remove_keys (list): Tag keys to remove after merge/replace.
                   expected_tag_ver: Optional optimistic-lock version. If it is
                           provided and current tags.tag_ver does not match, the
                           update fails.

           Returns:
                   ErrorID: If 0 success.
                   dict: {'order_uid': uid, 'tags': updated_tags, 'sync': True}

SetOrderTags(self, uid, tags) -> tuple[ErrorID, dict]
   Replace all tags of an existing order.

           This is a convenience wrapper for UpdateOrderTags(uid, tags=tags,
           merge=False). It only updates order tags and keeps all trading fields
           unchanged.

           Parameters:
                   uid : The order UID.
                   tags (dict): The complete tag dictionary to store.

           Returns:
                   ErrorID: If 0 success.
                   dict: {'order_uid': uid, 'tags': updated_tags, 'sync': True}

CloseOrder(self, uid, price, volume: float, slippage=None, arrow_color=None, tags=None) -> tuple[ErrorID, OrderResult]
   Close a order.

           Parameters:
                   uid : The order UID.
                   price (float): Close price.
                   volume (float): Number of lots.
                   slippage (float): Maximum price slippage for trading.
                   arrow_color (float): New color of the opening arrow on the MT4/5 chart.
                   tags (dict): Order tags

           Returns:
                   ErrorID: If 0 success.
                   OrderResult: The order result.


Close(self, shift=0, symbol=None) -> float
   Returns Close price value for the default symbol with default timeframe and shift.

           Parameters:
                   shift (int): Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).
                    symbol (str): The symbol name.
                            If None returns current symbol.

           Returns:
                   Close price.

DefaultTimeFrame(self)
   Returns the default time frame.

GetAccount(self)
   Returns the account data.

           Returns:
                   The account data.

GetClosedOrderUIDs(self, symbol: str = None, scope: int = DataScope.EA)
   Returns the UIDs of current closed orders.

           Parameters:
                   symbol: The symbol name.
                           If None returns current symbol.
                           If '*' returns all symbols.
                   scope:
                           EA: The current ea (default).
                           ACCOUNT: The current account.
                           EA_VERSION: The current ea version.

           Returns:
                   The uid list.

GetOpenedOrderUIDs(self, symbol: str = None, scope: int = DataScope.EA)
   Returns the UIDs of current opened orders.

           Parameters:
                   symbol: The symbol name.
                           If None returns current symbol.
                           If '*' returns all symbols.
                   scope:
                           EA: The current ea (default).
                           ACCOUNT: The current account.
                           EA_VERSION: The current ea version.


           Returns:
                   The uid list.


GetPendingOrderUIDs(self, symbol: str = None, scope: int = DataScope.EA)
   Returns the UIDs of current pending orders.

           Parameters:
                   symbol: The symbol name.
                           If None returns current symbol.
                           If '*' returns all symbols.
                   scope:
                           EA: The current ea (default).
                           ACCOUNT: The current account.
                           EA_VERSION: The current ea version.

           Returns:
                   The uid list.

GetOrder(self, order_uid: OrderUID)
   Returns the order object.

           Parameters:
                   order_uid (): The order uid.

           Returns:
                   The order object.

GetParam(self, name, default=None)
   Returns the EA parameter value.

           Parameters:
                   name (): The EA parameter name.
                   default (int): The EA parameter default value.

           Returns:
                   The EA parameter value.

EA_SETTINGS
   Read-only EA parameter accessor backed by GetParam/script_settings.params.

           Usage:
                   EA_SETTINGS.grid_pips
                   EA_SETTINGS.get("grid_pips", 0, "int")
                   EA_SETTINGS.get("enabled", False, "bool")

           Notes:
                   Attribute access returns None when the parameter is missing.
                   get(name, default, value_type) supports raw, bool, int and float.
                   EA_SETTINGS does not provide a write/update API.

EA parameter optimization metadata
   Pixiu stores EA parameters in script_settings.params. Each parameter may define
   optimization metadata inside config so external optimizers such as EAOptim can
   discover which parameters are safe to optimize and what default ranges to use.

           Recommended fields:
                   config.optimizable (bool):
                           Whether the parameter is allowed to be optimized.
                           Recommended default: false.

                   config.optimization (dict):
                           Optional optimization defaults. Recommended fields:
                           type, start, stop, step.
                           type usually matches config.type.

           Example:
                   AddParam(
                       "grid_atr_ratio",
                       value=0.5,
                       type="float",
                       min=0.1,
                       max=2.0,
                       required=True,
                       optimizable=True,
                       optimization={"type": "float", "start": 0.1, "stop": 1.5, "step": 0.1},
                       desc={"en": "Grid ATR ratio"}
                   )

                   AddParam(
                       "group_target_profit",
                       param={
                           "value": "1.0%",
                           "config": {
                               "type": "percent",
                               "required": False,
                               "optimizable": True,
                               "optimization": {
                                   "type": "percent",
                                   "start": "0.5%",
                                   "stop": "5.0%",
                                   "step": "0.5%"
                               }
                           }
                       }
                   )

           Notes:
                   Only expose parameters with config.optimizable=true in optimization UIs.
                   optimization.start/stop/step should use the same representation as the
                   parameter type: numbers for int/float, percentage strings for percent.
                   Runtime access through GetParam and EA_SETTINGS is unchanged; these
                   metadata fields are for tooling and validation.

GetSettings(self, name, default=None)
    Returns the EA Settings value.

            Parameters:
                    name (): The EA settings name.
                    default (int): The EA settings default value.

            Returns:
                    The EA settings value.

GetSymbol(self, symbol=None)
   Returns the symbol properties.

           Parameters:
                   symbol (str): The symbol name.

           Returns:
                   The symbol properties

GetSymbolData(self, symbol: str, timeframe: str, size: int)
   Get a symbol data.

           Parameters:
                   symbol (str): Symbol name.
                   timeframe (str): Timeframe. See the TimeFrame defining.
                   size (int): Maximum size.

           Returns:
                   Symbol data

High(self, shift=0, symbol=None) -> float
   Returns High price value for the default symbol with default timeframe and shift.

           Parameters:
                   shift (int): Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).
                   symbol (str): The symbol name.
                           If None returns current symbol.

           Returns:
                   High price.

Low(self, shift=0, symbol=None) -> float
   Returns Low price value for the default symbol with default timeframe and shift.

           Parameters:
                   shift (int): Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).
                   symbol (str): The symbol name.
                           If None returns current symbol.

           Returns:
                   Low price.

Open(self, shift=0, symbol=None) -> float
   Returns Open price value for the default symbol with default timeframe and shift.

           Parameters:
                   shift (int): Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).
                   symbol (str): The symbol name.
                           If None returns current symbol.

           Returns:
                   Open price.

OrderStats(self, order_uids)
   Returns the order statistics.

           Parameters:
                   order_uids : the list of order uids.

           Returns:
                   The order statistics.


StopTester(self, code: int = 0, message: str = None)
   Stop the EA tester. (For tester only.)

           Parameters:
                   code (int): Error code.
                   message (str): Error message.

           Returns:
                   None

Symbol(self) -> str
   Returns the current symbol name.

           Returns:
                   The symbol name.

SymbolInfo(self, item, symbol=None, default=None)
   Returns the symbol information.

           Parameters:
                   item (str): The symbol item name.
                   symbol (str): The symbol name.
                   default (): The default value.

           Returns:
                   The symbol information.

Time(self, shift=0, symbol=None) -> datetime.datetime
   Returns time value for the default symbol with default timeframe and shift.

           Parameters:
                   shift (int): Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).
                   symbol (str): The symbol name.
                           If None returns current symbol.

           Returns:
                   Time.

Volume(self, shift=0, symbol=None) -> float
   Returns volume value for the default symbol with default timeframe and shift.

           Parameters:
                   shift (int): Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).
                   symbol (str): The symbol name.
                           If None returns current symbol.

           Returns:
                   Volume price.

__init__(self)
   Initialize self.  See help(type(self)) for accurate signature.

iAD(self, symbol_data, shift=0)
   Chaikin A/D Line (Volume Indicators)

           Parameters:
                   symbol_data (object): The symbol data.
                   shift: Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).

           Returns:
                   Chaikin A/D Line

iADX(self, symbol_data, timeperiod, shift=0)
   Average Directional Movement Index (Momentum Indicators)

           Parameters:
                   symbol_data (object): The symbol data.
                   timeperiod (int): The time period.
                   shift: Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).

           Returns:
                   Average Directional Movement Index

iATR(self, symbol_data, timeperiod, shift=0)
   Average True Range (Volatility Indicators)

           Parameters:
                   symbol_data (object): The symbol data.
                   timeperiod (int): The time period.
                   shift: Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).

           Returns:
                   Average True Range

iBands(self, symbol_data, timeperiod, nbdevup, nbdevdn, matype, shift=0)
   Bollinger Bands (Overlap Studies)

           Parameters:
                   symbol_data (object): The symbol data.
                   timeperiod (int): The time period.
                   nbdevup (int): 2
                   nbdevdn (int): 2
                   ma_type: 0 (Simple Moving Average) ,For details see the TA-LIB
                   shift: Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).

           Returns:
                   Bollinger Bands

iCCI(self, symbol_data, timeperiod, shift=0)
   Commodity Channel Index (Momentum Indicators)

           Parameters:
                   symbol_data (object): The symbol data.
                   timeperiod (int): The time period.
                   shift: Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).

           Returns:
                   Commodity Channel Index

iChaikin(self, symbol_data, fastperiod, slowperiod, shift=0)
   Chaikin A/D Oscillator (Volume Indicators)

          Parameters:
                  symbol_data (object): The symbol data.
                  fastperiod (int): The fast period.
                  slowperiod (int): The low period.
                  shift: Index of the value taken from the buffer
                  (shift relative to the current the given amount of periods ago).

          Returns:
                  Chaikin A/D Oscillator

iDEMA(self, symbol_data, timeperiod, shift=0)
   Double Exponential Moving Average (Overlap Studies)

           Parameters:
                   symbol_data (object): The symbol data.
                   timeperiod (int): The time period.
                   shift: Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).

           Returns:
                   Double Exponential Moving Average

iMA(self, price_data, period, ma_type, shift=0)
   Calculates the Moving Average indicator and returns its value.

           Parameters:
                   price_data (object): The price data. (Close, Open, Low, etc...)
                   period (int): Averaging period for calculation.
                   ma_type: 0 (Simple Moving Average) ,For details see the TA-LIB
                   shift: Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).

           Returns:
                   Moving average value.

iMACD(self, symbol_data, fastperiod, slowperiod, signalperiod, shift=0)
   Moving Average Convergence/Divergence (Momentum Indicators)

           Parameters:
                   symbol_data (object): The symbol data.
                   fastperiod (int): The fast period.
                   slowperiod (int): The slow period.
                   signalperiod (int): The signal period.
                   shift: Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).

           Returns:
                   Moving Average Convergence/Divergence

iMFI(self, symbol_data, timeperiod, shift=0)
   Money Flow Index (Momentum Indicators)

           Parameters:
                   symbol_data (object): The symbol data.
                   timeperiod (int): The time period.
                   shift: Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).

           Returns:
                   Money Flow Index

iMomentum(self, symbol_data, timeperiod, shift=0)
   Momentum (Momentum Indicators)

           Parameters:
                   symbol_data (object): The symbol data.
                   timeperiod (int): The time period.
                   shift: Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).

           Returns:
                   Momentum

iOBV(self, symbol_data, shift=0)
   On Balance Volume (Volume Indicators)

           Parameters:
                   symbol_data (object): The symbol data.
                   shift: Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).

           Returns:
                   On Balance Volume

iRSI(self, symbol_data, timeperiod, shift=0)
   Relative Strength Index (Momentum Indicators)

           Parameters:
                   symbol_data (object): The symbol data.
                   timeperiod (int): The time period.
                   shift: Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).

           Returns:
                   Relative Strength Index

iSAR(self, symbol_data, acceleration, maximum, shift=0)
   Parabolic SAR (Overlap Studies)

           Parameters:
                   symbol_data (object): The symbol data.
                   acceleration (int): 0.02
                   maximum (int): 0.2
                   shift: Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).

           Returns:
                   Parabolic SAR

iStdDev(self, symbol_data, timeperiod, nbdev, shift=0)
   Standard Deviation (Statistic Functions)

           Parameters:
                   symbol_data (object): The symbol data.
                   timeperiod (int): The time period.
                   nbdev (int): 1
                   shift: Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).

           Returns:
                   Standard Deviation

iStochastic(self, symbol_data, fastk_period, slowk_period, slowk_matype, slowd_period, slowd_matype, shift=0)
   Stochastic (Momentum Indicators)

           Parameters:
                   symbol_data (object): The symbol data.
                   fastk_period (int): 5
                   slowk_period (int): 3
                   slowk_matype (int): 0
                   slowd_period (int): 3
                   slowd_matype (int): 0
                   shift: Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).

           Returns:
                   Stochastic

iTEMA(self, price_data, timeperiod, shift=0)
   Triple Exponential Moving Average (Overlap Studies)

           Parameters:
                   price_data (object): The price data.
                   timeperiod (int): The time period.
                   shift: Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).

           Returns:
                   Triple Exponential Moving Average

iWPR(self, symbol_data, timeperiod, shift=0)
   Williams' %R (Momentum Indicators)

           Parameters:
                   symbol_data (object): The symbol data.
                   timeperiod (int): The time period.
                   shift: Index of the value taken from the buffer
                   (shift relative to the current the given amount of periods ago).

           Returns:
                   Williams' %R

WaitCommand(self, uid, timeout=120)
   Waiting for a asynchronous command execution。

          Parameters:
                  uid : The command UID.
                  timeout : Timeout （seconds）
          Returns:
                  ErrorID: If 0 success.
                  CommandResult: If failed returns None.
                  

 AcquireLock(self, name, timeout=60) -> bool:
     Acquire a lock

             Parameters:
                     name : The lock name
                     timeout : Lock timeout （seconds）
             Returns:
                     If True success.
     

 ReleaseLock(self, name):
     Release a lock

             Parameters:
                     name : The lock name
     

 Plot(self, series):
     Plot
     
             Parameters:
                     series


 DeleteData(self, name, scope: int = DataScope.EA) -> ErrorID:
     Delete data

             Parameters:
                     name : The data name
                     scope : The data scope (current EA settings `EA_SETTINGS`, current account + current EA `ACCOUNT_EA`, EA version, EA, Account)
             Returns:
                     The errorid.

 LoadData(self, name, scope: int = DataScope.EA, format='json', path=None):
     Load data

             Parameters:
                     name : The data name
                     scope : The data scope (current EA settings `EA_SETTINGS`, current account + current EA `ACCOUNT_EA`, EA version, EA, Account)
                     format: Only 'json'; existing JSON5 decoding is retained.
                     path: None (legacy full read), or a list/tuple of exact string keys and non-negative integer array indexes.
             Returns:
                     Full data or an independent copy of the selected subtree; None if stored data is absent.
             Raises (path reads):
                     KeyError / IndexError for missing keys / out-of-range indexes.
                     TypeError for invalid path/container types; ValueError for negative indexes.
                     Original JSON5 decoder errors propagate.
 
 SaveData(self, name, data, scope: int = DataScope.EA, format='json') -> ErrorID:
     Save data

             Parameters:
                     name : The data name
                     scope : The data scope (current EA settings `EA_SETTINGS`, current account + current EA `ACCOUNT_EA`, EA version, EA, Account)
                     format: Only support JSON.
             Returns:
                     The errorid.
 
 Notify(self, message) -> ErrorID:
     Send a notification

             Parameters:
                     message: The content of notification
             Returns:
                     The errorid.
                  
                   
```

### LoadData Path Reads

`path` is optional and appended after the existing three arguments. Existing calls,
including `path=None`, still decode the entire stored value on every call and retain
their existing return values, exceptions and copy behavior.

```python
scope = DataScope.ACCOUNT_EA
SaveData("strategy_state", {
    "controls": {"enabled": True, "volume": 0.01},
    "orders": [{"price": 1.25}],
    "history": []
}, scope=scope)

state = LoadData("strategy_state", scope=scope)  # Unchanged full read.
controls = LoadData("strategy_state", scope=scope, path=["controls"])
price = LoadData("strategy_state", scope, "json", ("orders", 0, "price"))
controls["volume"] = 0.02  # Does not modify storage or any later read.
```

Paths traverse JSON objects and arrays only. Keys are literal strings (`"a.b"` is
one key, not two); array indexes are non-negative integers. Booleans, negative indexes,
slices, JSONPath expressions, wildcard expansion and attribute access are not supported.
An empty list/tuple selects the root. A selected JSON `null` returns `None`; so does an
absent stored record or a record saved as `None`. Missing selected keys raise `KeyError`,
out-of-range indexes raise `IndexError`, and traversing a scalar/null or using an invalid
path/container type raises `TypeError`. Negative indexes raise `ValueError`. For JSON
reads the path is validated even if the record is absent. Unsupported formats retain
the previous `None` result.

In the tester, opt-in path reads reuse a private, bounded LRU of decoded JSON5 trees.
Each tester has its own cache, cleared on run initialization, with at most 32 entries
and a 16 MiB estimated retained-payload budget (not a process RSS limit). Entries are
keyed by the existing resolved storage namespace and record name; each read checks
the current raw stored value before reuse. `SaveData`/`DeleteData` invalidate affected
entries immediately, and writes by another tester sharing storage or direct bucket
replacement are detected on the next read. Invalid replacement JSON5 raises the original
decoder error instead of returning an older cached value. Non-string raw inputs are not
cached. Oversized entries are decoded and projected normally without being retained.

Returned dictionaries/lists are deep copies of **only the selected subtree**; editing
them does not persist changes. Use `SaveData` to persist a complete updated record.
All existing `DataScope` rules remain unchanged, including account/server/EA isolation
for `ACCOUNT_EA`; this option does not add new isolation rules to other scopes.

There is no automatic speedup for existing calls. Path reads are useful for repeated
small selections from a large, infrequently changed record. A first read still decodes
the full record; frequent writes and large selections can outweigh cache savings.
`path=[]` clones the whole decoded tree and can be slower than a legacy full read.
Custom API implementations/runners must support the optional argument before an EA
uses it; a runner without that support does not silently fall back to a different result.
