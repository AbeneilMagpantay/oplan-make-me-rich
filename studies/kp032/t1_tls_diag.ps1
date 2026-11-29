# KP-032 follow-up: TLS diagnosis with verification ON. Windows PowerShell 5.1 / .NET Framework.
# For each host: DNS resolution; TCP connect (15 s timeout); TLS 1.2 handshake with SslStream.AuthenticateAsClient
# (SNI = host, no client certificate, revocation check off as ordered). The validation callback is a compiled C#
# method that RECORDS the presented certificate and the chain the operating system built, and RETURNS
# (sslPolicyErrors == SslPolicyErrors.None): the operating system's own verdict, never overridden.
# No HTTP request, no websocket upgrade, no application byte is sent after the handshake; the connection is closed.
# The trust stores are snapshotted (thumbprints) before and after, to record any root Windows installs on its own.
# api.aggr.trade is NOT contacted (rule R2).

$ErrorActionPreference = 'Stop'
# The raw record holds this machine's resolved addresses and its certificate stores. It is written OUTSIDE the
# repository, under the git-ignored _build folder, never next to this script. (The copy that ran on 2026-11-29
# lived in that folder and wrote next to itself; this is the only difference between the two.)
$root = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path))
$outDir = Join-Path $root '_build\kp032_stage0\tls_diag'
if (-not (Test-Path -LiteralPath $outDir)) { New-Item -ItemType Directory -Force -Path $outDir | Out-Null }
$outFile = Join-Path $outDir 'tls_diag_result.json'

$cs = @'
using System;
using System.Collections.Generic;
using System.Net;
using System.Net.Security;
using System.Net.Sockets;
using System.Security.Authentication;
using System.Security.Cryptography.X509Certificates;
using System.Threading.Tasks;

namespace Kp032Diag
{
    public class ChainElementInfo
    {
        public string Subject;
        public string Issuer;
        public string Thumbprint;
        public string NotBefore;
        public string NotAfter;
        public List<string> Status = new List<string>();
    }

    public class ProbeResult
    {
        public string Host;
        public int Port;
        public string Address;
        public bool TcpConnected;
        public bool CallbackInvoked;
        public bool AcceptedBySystem;
        public bool HandshakeCompleted;
        public string PolicyErrors;
        public string Subject;
        public string Issuer;
        public string NotBefore;
        public string NotAfter;
        public string Thumbprint;
        public string Serial;
        public string SubjectAltNames;
        public List<ChainElementInfo> Chain = new List<ChainElementInfo>();
        public List<string> ChainStatus = new List<string>();
        public string Protocol;
        public string Cipher;
        public string Outcome;
        public string ErrorType;
        public string ErrorMessage;
        public string InnerErrorType;
        public string InnerErrorMessage;
        public string RecordError;
        public string StartedUtc;
        public string EndedUtc;
    }

    public class Prober
    {
        private readonly ProbeResult r;

        public Prober(ProbeResult result)
        {
            r = result;
        }

        // The verdict is computed first, from the operating system's sslPolicyErrors only, and returned unchanged.
        public bool Validate(object sender, X509Certificate certificate, X509Chain chain, SslPolicyErrors sslPolicyErrors)
        {
            bool verdict = (sslPolicyErrors == SslPolicyErrors.None);
            r.CallbackInvoked = true;
            r.AcceptedBySystem = verdict;
            r.PolicyErrors = sslPolicyErrors.ToString();
            try
            {
                Record(certificate, chain);
            }
            catch (Exception e)
            {
                r.RecordError = e.GetType().Name + ": " + e.Message;
            }
            return verdict;
        }

        private void Record(X509Certificate certificate, X509Chain chain)
        {
            if (certificate != null)
            {
                X509Certificate2 c2 = certificate as X509Certificate2;
                if (c2 == null)
                {
                    c2 = new X509Certificate2(certificate);
                }
                r.Subject = c2.Subject;
                r.Issuer = c2.Issuer;
                r.NotBefore = c2.NotBefore.ToUniversalTime().ToString("o");
                r.NotAfter = c2.NotAfter.ToUniversalTime().ToString("o");
                r.Thumbprint = c2.Thumbprint;
                r.Serial = c2.SerialNumber;
                foreach (X509Extension ext in c2.Extensions)
                {
                    if (ext.Oid != null && ext.Oid.Value == "2.5.29.17")
                    {
                        r.SubjectAltNames = ext.Format(false);
                    }
                }
            }
            if (chain != null)
            {
                foreach (X509ChainElement el in chain.ChainElements)
                {
                    ChainElementInfo info = new ChainElementInfo();
                    info.Subject = el.Certificate.Subject;
                    info.Issuer = el.Certificate.Issuer;
                    info.Thumbprint = el.Certificate.Thumbprint;
                    info.NotBefore = el.Certificate.NotBefore.ToUniversalTime().ToString("o");
                    info.NotAfter = el.Certificate.NotAfter.ToUniversalTime().ToString("o");
                    foreach (X509ChainStatus s in el.ChainElementStatus)
                    {
                        info.Status.Add(s.Status.ToString() + ": " + (s.StatusInformation ?? "").Trim());
                    }
                    r.Chain.Add(info);
                }
                foreach (X509ChainStatus s in chain.ChainStatus)
                {
                    r.ChainStatus.Add(s.Status.ToString() + ": " + (s.StatusInformation ?? "").Trim());
                }
            }
        }

        public static ProbeResult Probe(string host, int port, IPAddress address, int timeoutMs)
        {
            ProbeResult r = new ProbeResult();
            r.Host = host;
            r.Port = port;
            r.Address = address.ToString();
            r.StartedUtc = DateTime.UtcNow.ToString("o");
            TcpClient tcp = null;
            SslStream ssl = null;
            try
            {
                tcp = new TcpClient(address.AddressFamily);
                Task t = tcp.ConnectAsync(address, port);
                if (!t.Wait(timeoutMs))
                {
                    r.Outcome = "tcp-timeout";
                    return r;
                }
                r.TcpConnected = tcp.Connected;
                NetworkStream ns = tcp.GetStream();
                ns.ReadTimeout = timeoutMs;
                ns.WriteTimeout = timeoutMs;
                Prober p = new Prober(r);
                ssl = new SslStream(ns, false, new RemoteCertificateValidationCallback(p.Validate));
                ssl.AuthenticateAsClient(host, null, SslProtocols.Tls12, false);
                r.HandshakeCompleted = true;
                r.Protocol = ssl.SslProtocol.ToString();
                r.Cipher = ssl.CipherAlgorithm.ToString() + " " + ssl.CipherStrength.ToString() + " / " +
                           ssl.HashAlgorithm.ToString() + " / " + ssl.KeyExchangeAlgorithm.ToString();
                r.Outcome = "accepted-by-system";
            }
            catch (Exception ex)
            {
                Exception e = ex;
                AggregateException ae = ex as AggregateException;
                if (ae != null && ae.InnerException != null)
                {
                    e = ae.InnerException;
                }
                r.ErrorType = e.GetType().FullName;
                r.ErrorMessage = e.Message;
                if (e.InnerException != null)
                {
                    r.InnerErrorType = e.InnerException.GetType().FullName;
                    r.InnerErrorMessage = e.InnerException.Message;
                }
                if (r.CallbackInvoked && !r.AcceptedBySystem)
                {
                    r.Outcome = "rejected-by-system";
                }
                else if (r.CallbackInvoked && r.AcceptedBySystem)
                {
                    r.Outcome = "accepted-by-system-then-handshake-failed";
                }
                else if (!r.TcpConnected)
                {
                    r.Outcome = "tcp-failed";
                }
                else
                {
                    r.Outcome = "handshake-failed-before-certificate-verdict";
                }
            }
            finally
            {
                if (ssl != null)
                {
                    try { ssl.Dispose(); } catch { }
                }
                if (tcp != null)
                {
                    try { tcp.Close(); } catch { }
                }
                r.EndedUtc = DateTime.UtcNow.ToString("o");
            }
            return r;
        }
    }
}
'@

Add-Type -TypeDefinition $cs -Language CSharp

$targets = @(
    @{ host = 'public.bybit.com';               port = 443;  group = 'venue' },
    @{ host = 'www.okx.com';                    port = 443;  group = 'venue' },
    @{ host = 'api.exchange.coinbase.com';      port = 443;  group = 'venue' },
    @{ host = 'api-pub.bitfinex.com';           port = 443;  group = 'venue (also the Bitfinex feed host)' },
    @{ host = 'api.kraken.com';                 port = 443;  group = 'venue' },
    @{ host = 'github.com';                     port = 443;  group = 'control' },
    @{ host = 'api.github.com';                 port = 443;  group = 'control' },
    @{ host = 'raw.githubusercontent.com';      port = 443;  group = 'control' },
    @{ host = 'data.binance.vision';            port = 443;  group = 'control' },
    @{ host = 'aggr.trade';                     port = 443;  group = 'control' },
    @{ host = 'stream.bybit.com';               port = 443;  group = 'feed (bybit.js)' },
    @{ host = 'ws.okx.com';                     port = 8443; group = 'feed (okex.js names port 8443)' },
    @{ host = 'ws.okx.com';                     port = 443;  group = 'feed (okex.js host, port 443 as ordered)' },
    @{ host = 'advanced-trade-ws.coinbase.com'; port = 443;  group = 'feed (coinbase.js)' },
    @{ host = 'ws-feed.exchange.coinbase.com';  port = 443;  group = 'feed (coinbase.js)' },
    @{ host = 'futures.kraken.com';             port = 443;  group = 'feed (kraken.js)' },
    @{ host = 'ws.kraken.com';                  port = 443;  group = 'feed (kraken.js)' },
    @{ host = 'dstream.binance.com';            port = 443;  group = 'feed (binance_futures.js)' },
    @{ host = 'fstream.binance.com';            port = 443;  group = 'feed (binance_futures.js)' }
)
foreach ($t in $targets) {
    if ($t.host -ieq 'api.aggr.trade') { throw 'api.aggr.trade must not be contacted (R2)' }
}

function Get-AddrClass([System.Net.IPAddress]$ip) {
    $b = $ip.GetAddressBytes()
    if ($ip.AddressFamily -eq [System.Net.Sockets.AddressFamily]::InterNetwork) {
        if ($b[0] -eq 10) { return 'private (10/8)' }
        if ($b[0] -eq 172 -and $b[1] -ge 16 -and $b[1] -le 31) { return 'private (172.16/12)' }
        if ($b[0] -eq 192 -and $b[1] -eq 168) { return 'private (192.168/16)' }
        if ($b[0] -eq 127) { return 'loopback' }
        if ($b[0] -eq 0) { return 'unspecified (0/8)' }
        if ($b[0] -eq 169 -and $b[1] -eq 254) { return 'link-local' }
        if ($b[0] -eq 100 -and $b[1] -ge 64 -and $b[1] -le 127) { return 'shared/CGNAT (100.64/10)' }
        if ($b[0] -eq 198 -and ($b[1] -eq 18 -or $b[1] -eq 19)) { return 'benchmark 198.18/15 (fake-IP proxy range)' }
        return 'public'
    }
    if ($ip.Equals([System.Net.IPAddress]::IPv6Loopback)) { return 'loopback' }
    if ($ip.IsIPv6LinkLocal) { return 'link-local' }
    if (($b[0] -band 0xfe) -eq 0xfc) { return 'private (ULA fc00::/7)' }
    return 'public'
}

function Get-StoreSnapshot {
    $stores = @('Cert:\LocalMachine\Root', 'Cert:\LocalMachine\AuthRoot', 'Cert:\CurrentUser\Root',
                'Cert:\LocalMachine\CA', 'Cert:\CurrentUser\CA')
    $snap = [ordered]@{}
    foreach ($s in $stores) {
        try {
            $snap[$s] = @(Get-ChildItem -Path $s | ForEach-Object {
                [ordered]@{ thumbprint = $_.Thumbprint; subject = $_.Subject }
            })
        } catch {
            $snap[$s] = @()
        }
    }
    return $snap
}

$before = Get-StoreSnapshot
$globalCallbackIsNull = ($null -eq [System.Net.ServicePointManager]::ServerCertificateValidationCallback)

$results = @()
foreach ($t in $targets) {
    $rec = [ordered]@{ host = $t.host; port = $t.port; group = $t.group }
    try {
        $addrs = [System.Net.Dns]::GetHostAddresses($t.host)
        $rec.addresses = @($addrs | ForEach-Object { [ordered]@{ address = $_.ToString(); class = (Get-AddrClass $_) } })
        $rec.address_count = $addrs.Count
        $v4 = @($addrs | Where-Object { $_.AddressFamily -eq [System.Net.Sockets.AddressFamily]::InterNetwork })
        $pick = $null
        if ($v4.Count -gt 0) { $pick = $v4[0] } elseif ($addrs.Count -gt 0) { $pick = $addrs[0] }
        if ($null -eq $pick) {
            $rec.outcome = 'dns-no-address'
        } else {
            $p = [Kp032Diag.Prober]::Probe($t.host, [int]$t.port, $pick, 15000)
            $rec.probe = $p
            $rec.outcome = $p.Outcome
        }
    } catch {
        $rec.outcome = 'dns-failed'
        $rec.dns_error = $_.Exception.GetType().FullName + ': ' + $_.Exception.Message
    }
    $results += [pscustomobject]$rec
    $pp = $rec.probe
    $cls = ''
    if ($rec.addresses) { $cls = (@($rec.addresses | ForEach-Object { $_.class }) | Sort-Object -Unique) -join ',' }
    Write-Output ("{0}:{1} | addrs {2} [{3}] | {4} | errors={5} | subject={6} | issuer={7}" -f `
        $t.host, $t.port, $rec.address_count, $cls, $rec.outcome, $pp.PolicyErrors, $pp.Subject, $pp.Issuer)
}

$after = Get-StoreSnapshot

# Per chain element: in which store (snapshot BEFORE the handshakes) its thumbprint already was.
$beforeIndex = @{}
foreach ($k in $before.Keys) {
    foreach ($c in $before[$k]) {
        if (-not $beforeIndex.ContainsKey($c.thumbprint)) { $beforeIndex[$c.thumbprint] = @() }
        $beforeIndex[$c.thumbprint] += $k
    }
}
foreach ($r in $results) {
    if ($r.probe -and $r.probe.Chain) {
        $r | Add-Member -NotePropertyName chain_elements_in_stores_before -NotePropertyValue @(
            $r.probe.Chain | ForEach-Object {
                $where = @()
                if ($beforeIndex.ContainsKey($_.Thumbprint)) { $where = $beforeIndex[$_.Thumbprint] }
                [ordered]@{ subject = $_.Subject; thumbprint = $_.Thumbprint; stores_before = $where }
            })
    }
}

$storeDiff = [ordered]@{}
foreach ($k in $before.Keys) {
    $b = @($before[$k] | ForEach-Object { $_.thumbprint })
    $a = @($after[$k] | ForEach-Object { $_.thumbprint })
    $added = @($after[$k] | Where-Object { $b -notcontains $_.thumbprint })
    $removed = @($before[$k] | Where-Object { $a -notcontains $_.thumbprint })
    $storeDiff[$k] = [ordered]@{ count_before = $b.Count; count_after = $a.Count; added = $added; removed = $removed }
}

$ndp = $null
try { $ndp = (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\NET Framework Setup\NDP\v4\Full').Release } catch { }

$doc = [ordered]@{
    made_utc = (Get-Date).ToUniversalTime().ToString('o')
    rule = 'TLS 1.2 handshake only; verdict = (SslPolicyErrors == None) from the operating system; nothing sent after the handshake; api.aggr.trade not contacted'
    powershell = $PSVersionTable.PSVersion.ToString()
    clr = $PSVersionTable.CLRVersion.ToString()
    netfx_release = $ndp
    os = [System.Environment]::OSVersion.VersionString
    global_ServicePointManager_callback_is_null = $globalCallbackIsNull
    results = $results
    store_snapshot_diff = $storeDiff
    store_snapshot_before = $before
}
$doc | ConvertTo-Json -Depth 10 | Out-File -FilePath $outFile -Encoding utf8
Write-Output ("written: " + $outFile)
foreach ($k in $storeDiff.Keys) {
    Write-Output ("{0}: before {1}, after {2}, added {3}, removed {4}" -f $k, $storeDiff[$k].count_before, `
        $storeDiff[$k].count_after, @($storeDiff[$k].added).Count, @($storeDiff[$k].removed).Count)
}
