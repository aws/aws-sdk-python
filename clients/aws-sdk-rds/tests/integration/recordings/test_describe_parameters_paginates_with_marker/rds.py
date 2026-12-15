# Recorded by smithy_test. Review it for anything identifying before committing.
from inspect import cleandoc

from smithy_test import HTTPMockController


def install(controller: HTTPMockController) -> None:
    (
        controller.expect_operation("DescribeDBParameters")
        .times(3)
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000",
                "Content-Type": "text/xml",
                "Content-Length": "10291",
            },
            body=cleandoc(
                r"""
                <DescribeDBParametersResponse xmlns="http://rds.amazonaws.com/doc/2014-10-31/">
                  <DescribeDBParametersResult>
                    <Marker>YmlubG9nX2dyb3VwX2NvbW1pdF9zeW5jX25vX2RlbGF5X2NvdW50</Marker>
                    <Parameters>
                      <Parameter>
                        <AllowedValues>0,1</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>boolean</DataType>
                        <Description>Automatically set all granted roles as active after the user has authenticated successfully.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>activate_all_roles_on_login</ParameterName>
                        <IsModifiable>true</IsModifiable>
                        <ParameterValue>0</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0,1</AllowedValues>
                        <ApplyType>static</ApplyType>
                        <DataType>boolean</DataType>
                        <Description>Controls whether user-defined functions that have only an xxx symbol for the main function can be loaded</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>allow-suspicious-udfs</ParameterName>
                        <IsModifiable>false</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0,1</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>boolean</DataType>
                        <Description>Sets the autocommit mode</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>autocommit</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0,1</AllowedValues>
                        <ApplyType>static</ApplyType>
                        <DataType>boolean</DataType>
                        <Description>Controls whether the server autogenerates SSL key and certificate files in the data directory, if they do not already exist.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>auto_generate_certs</ParameterName>
                        <IsModifiable>false</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>1-65535</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>integer</DataType>
                        <Description>Intended for use with master-to-master replication, and can be used to control the operation of AUTO_INCREMENT columns</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>auto_increment_increment</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>1-65535</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>integer</DataType>
                        <Description>Determines the starting point for the AUTO_INCREMENT column value</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>auto_increment_offset</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0,1</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>boolean</DataType>
                        <Description>When this variable has a value of 1 (the default), the server automatically grants the EXECUTE and ALTER ROUTINE privileges to the creator of a stored routine, if the user cannot already execute and alter or drop the routine.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>automatic_sp_privileges</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0,1</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>boolean</DataType>
                        <Description>This variable controls whether ALTER TABLE implicitly upgrades temporal columns found to be in pre-5.6.4 format.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>avoid_temporal_upgrade</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>1-65535</AllowedValues>
                        <ApplyType>static</ApplyType>
                        <DataType>integer</DataType>
                        <Description>The number of outstanding connection requests MySQL can have</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>back_log</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <ApplyType>static</ApplyType>
                        <DataType>string</DataType>
                        <Description>The MySQL installation base directory.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>system</Source>
                        <ParameterName>basedir</ParameterName>
                        <IsModifiable>false</IsModifiable>
                        <ParameterValue>/rdsdbbin/mysql</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0,1</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>boolean</DataType>
                        <Description> </Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>big_tables</ParameterName>
                        <IsModifiable>false</IsModifiable>
                        <ParameterValue>0</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <ApplyType>static</ApplyType>
                        <DataType>string</DataType>
                        <Description> </Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>bind_address</ParameterName>
                        <IsModifiable>false</IsModifiable>
                        <ParameterValue>*</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>4096-18446744073709547520</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>integer</DataType>
                        <Description>The size of the cache to hold the SQL statements for the binary log during a transaction.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>system</Source>
                        <ParameterName>binlog_cache_size</ParameterName>
                        <IsModifiable>true</IsModifiable>
                        <ParameterValue>32768</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>NONE,CRC32</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>string</DataType>
                        <Description>When enabled, this variable causes the master to write a checksum for each event in the binary log.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>binlog_checksum</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0,1</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>boolean</DataType>
                        <Description> </Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>binlog_direct_non_transactional_updates</ParameterName>
                        <IsModifiable>false</IsModifiable>
                        <ParameterValue>0</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>IGNORE_ERROR,ABORT_SERVER</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>string</DataType>
                        <Description>Controls what happens when the server cannot write to the binary log.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>binlog_error_action</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0-4294967295</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>integer</DataType>
                        <Description>If non-zero, binary logs will be purged after expire_logs_days days; If this option alone is set on the command line or in a configuration file, it overrides the default value for binlog-expire-logs-seconds. If both options are set to nonzero values, binlog-expire-logs-seconds takes priority. Possible purges happen at startup and at binary log rotation.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>binlog_expire_logs_seconds</ParameterName>
                        <IsModifiable>false</IsModifiable>
                        <ParameterValue>2592000</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>ROW,STATEMENT,MIXED</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>string</DataType>
                        <Description>Row-based, Statement-based or Mixed replication</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>system</Source>
                        <ParameterName>binlog_format</ParameterName>
                        <IsModifiable>true</IsModifiable>
                        <ParameterValue>MIXED</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0-1000000</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>integer</DataType>
                        <Description>Controls how many microseconds the binary log commit waits before synchronizing the binary log file to disk.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>binlog_group_commit_sync_delay</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0-1000000</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>integer</DataType>
                        <Description>The maximum number of transactions to wait for before aborting the current delay as specified by binlog-group-commit-sync-delay.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>binlog_group_commit_sync_no_delay_count</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                    </Parameters>
                  </DescribeDBParametersResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000001</RequestId>
                  </ResponseMetadata>
                </DescribeDBParametersResponse>
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000",
                "Content-Type": "text/xml",
                "Content-Length": "11969",
            },
            body=cleandoc(
                r"""
                <DescribeDBParametersResponse xmlns="http://rds.amazonaws.com/doc/2014-10-31/">
                  <DescribeDBParametersResult>
                    <Marker>Y2hhcmFjdGVyX3NldF9maWxlc3lzdGVt</Marker>
                    <Parameters>
                      <Parameter>
                        <AllowedValues>0,1</AllowedValues>
                        <ApplyType>static</ApplyType>
                        <DataType>boolean</DataType>
                        <Description>Controls how binary logs are iterated during GTID recovery</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>binlog_gtid_simple_recovery</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0-100000</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>integer</DataType>
                        <Description>How long in microseconds to keep reading transactions from the flush queue before proceeding with the group commit (and syncing the log to disk, if sync_binlog is greater than 0). If the value is 0 (the default), there is no timeout and the server keeps reading new transactions until the queue is empty.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>binlog_max_flush_queue_time</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0,1</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>boolean</DataType>
                        <Description>If this variable is enabled (the default), transactions are committed in the same order they are written to the binary log. If disabled, transactions may be committed in parallel.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>binlog_order_commits</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>full,minimal,noblob</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>string</DataType>
                        <Description>Whether the server logs full or minmal rows with row-based replication.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>binlog_row_image</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>FULL,MINIMAL</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>string</DataType>
                        <Description>Controls whether metadata is logged using FULL or MINIMAL format. FULL causes all metadata to be logged; MINIMAL means that only metadata actually required by slave is logged. Default: MINIMAL.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>binlog_row_metadata</ParameterName>
                        <IsModifiable>true</IsModifiable>
                        <ParameterValue>MINIMAL</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0,1</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>boolean</DataType>
                        <Description>When enabled, it causes a MySQL 5.6.2 or later server to write informational log events such as row query log events into its binary log.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>binlog_rows_query_log_events</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>PARTIAL_JSON</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>string</DataType>
                        <Description>When set to PARTIAL_JSON, this option enables a space-efficient row-based binary log format for UPDATE statements that modify a JSON value using only the functions JSON_SET, JSON_REPLACE, and JSON_REMOVE. For such updates, only the modified parts of the JSON document are included in the binary log, so small changes of big documents may need significantly less space.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>binlog_row_value_options</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>4096-18446744073709547520</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>integer</DataType>
                        <Description>This variable determines the size of the cache for the binary log to hold nontransactional statements issued during a transaction.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>binlog_stmt_cache_size</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>1-1000000</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>integer</DataType>
                        <Description>Maximum number of rows to keep in the writeset history.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>binlog_transaction_dependency_history_size</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>COMMIT_ORDER,WRITESET,WRITESET_SESSION</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>list</DataType>
                        <Description>Selects the source of dependency information from which to assess which transactions can be executed in parallel by the slave's multi-threaded applier. Possible values are COMMIT_ORDER, WRITESET and WRITESET_SESSION.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>binlog_transaction_dependency_tracking</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>aes-128-ecb,aes-192-ecb,aes-256-ecb,aes-128-cbc,aes-192-cbc,aes-256-cbc</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>string</DataType>
                        <Description>This variable controls the block encryption mode for block-based algorithms such as AES. It affects encryption for AES_ENCRYPT() and AES_DECRYPT().</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>block_encryption_mode</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0-18446744073709547520</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>integer</DataType>
                        <Description>Limits the size of the MyISAM cache tree in bytes per thread.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>bulk_insert_buffer_size</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0,1</AllowedValues>
                        <ApplyType>static</ApplyType>
                        <DataType>boolean</DataType>
                        <Description>Auto generate RSA keys at server startup if corresponding system variables are not specified and key files are not present at the default location.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>caching_sha2_password_auto_generate_rsa_keys</ParameterName>
                        <IsModifiable>false</IsModifiable>
                        <ParameterValue>1</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <ApplyType>static</ApplyType>
                        <DataType>string</DataType>
                        <Description>A fully qualified path to the private RSA key used for authentication.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>caching_sha2_password_private_key_path</ParameterName>
                        <IsModifiable>false</IsModifiable>
                        <ParameterValue>private_key.pem</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <ApplyType>static</ApplyType>
                        <DataType>string</DataType>
                        <Description>A fully qualified path to the public RSA key used for authentication.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>caching_sha2_password_public_key_path</ParameterName>
                        <IsModifiable>false</IsModifiable>
                        <ParameterValue>public_key.pem</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>big5,dec8,cp850,hp8,koi8r,latin1,latin2,swe7,ascii,ujis,sjis,hebrew,tis620,euckr,koi8u,gb2312,greek,cp1250,gbk,latin5,armscii8,utf8,cp866,keybcs2,macce,macroman,cp852,latin7,utf8mb4,cp1251,cp1256,cp1257,binary,geostd8,cp932,eucjpms</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>string</DataType>
                        <Description>The character set for statements that arrive from the client.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>character_set_client</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0,1</AllowedValues>
                        <ApplyType>static</ApplyType>
                        <DataType>boolean</DataType>
                        <Description>Don't ignore character set information sent by the client.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>character-set-client-handshake</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>big5,dec8,cp850,hp8,koi8r,latin1,latin2,swe7,ascii,ujis,sjis,hebrew,tis620,euckr,koi8u,gb2312,greek,cp1250,gbk,latin5,armscii8,utf8,ucs2,cp866,keybcs2,macce,macroman,cp852,latin7,utf8mb4,cp1251,utf16,cp1256,cp1257,utf32,binary,geostd8,cp932,eucjpms</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>string</DataType>
                        <Description>The character set used for literals that do not have a character set introducer and for number-to-string conversion.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>character_set_connection</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>big5,dec8,cp850,hp8,koi8r,latin1,latin2,swe7,ascii,ujis,sjis,hebrew,tis620,euckr,koi8u,gb2312,greek,cp1250,gbk,latin5,armscii8,utf8,ucs2,cp866,keybcs2,macce,macroman,cp852,latin7,utf8mb4,cp1251,utf16,cp1256,cp1257,utf32,binary,geostd8,cp932,eucjpms</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>string</DataType>
                        <Description>The character set used by the default database.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>character_set_database</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>big5,dec8,cp850,hp8,koi8r,latin1,latin2,swe7,ascii,ujis,sjis,hebrew,tis620,euckr,koi8u,gb2312,greek,cp1250,gbk,latin5,armscii8,utf8,ucs2,cp866,keybcs2,macce,macroman,cp852,latin7,utf8mb4,cp1251,utf16,cp1256,cp1257,utf32,binary,geostd8,cp932,eucjpms</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>string</DataType>
                        <Description>The file system character set.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>character_set_filesystem</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                    </Parameters>
                  </DescribeDBParametersResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000002</RequestId>
                  </ResponseMetadata>
                </DescribeDBParametersResponse>
                """
            ),
        )
        .respond_with(
            status_code=200,
            headers={
                "x-amzn-RequestId": "RECORDED-REQUEST-ID",
                "Strict-Transport-Security": "max-age=31536000",
                "Content-Type": "text/xml",
                "Content-Length": "16590",
            },
            body=cleandoc(
                r"""
                <DescribeDBParametersResponse xmlns="http://rds.amazonaws.com/doc/2014-10-31/">
                  <DescribeDBParametersResult>
                    <Marker>ZGVmYXVsdF93ZWVrX2Zvcm1hdA==</Marker>
                    <Parameters>
                      <Parameter>
                        <AllowedValues>big5,dec8,cp850,hp8,koi8r,latin1,latin2,swe7,ascii,ujis,sjis,hebrew,tis620,euckr,koi8u,gb2312,greek,cp1250,gbk,latin5,armscii8,utf8,ucs2,cp866,keybcs2,macce,macroman,cp852,latin7,utf8mb4,cp1251,utf16,cp1256,cp1257,utf32,binary,geostd8,cp932,eucjpms</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>string</DataType>
                        <Description>The character set used for returning query results to the client.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>character_set_results</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <ApplyType>static</ApplyType>
                        <DataType>string</DataType>
                        <Description> </Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>character_sets_dir</ParameterName>
                        <IsModifiable>false</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>big5,dec8,cp850,hp8,koi8r,latin1,latin2,swe7,ascii,ujis,sjis,hebrew,tis620,euckr,koi8u,gb2312,greek,cp1250,gbk,latin5,armscii8,utf8,ucs2,cp866,keybcs2,macce,macroman,cp852,latin7,utf8mb4,cp1251,utf16,cp1256,cp1257,utf32,binary,geostd8,cp932,eucjpms</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>string</DataType>
                        <Description>The server's default character set.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>character_set_server</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0,1</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>boolean</DataType>
                        <Description>Controls whether the mysql_native_password and sha256_password built-in authentication plugins support proxy users.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>check_proxy_users</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>big5_chinese_ci,big5_bin,cp850_general_ci,cp850_bin,hp8_bin,latin1_german1_ci,latin1_swedish_ci,latin1_danish_ci,latin1_german2_ci,latin1_bin,latin1_general_ci,latin1_general_cs,latin1_spanish_ci,latin2_general_ci,swe7_bin,ascii_general_ci,ascii_bin,ujis_japanese_ci,ujis_bin,sjis_japanese_ci,sjis_bin,hebrew_general_ci,hebrew_bin,tis620_thai_ci,euckr_korean_ci,euckr_bin,gb2312_chinese_ci,greek_general_ci,cp1250_croatian_ci,cp1250_bin,gbk_chinese_ci,gbk_bin,latin5_turkish_ci,armscii8_general_ci,armscii8_bin,utf8_general_ci,utf8_bin,utf8_unicode_ci,utf8_icelandic_ci,utf8_latvian_ci,utf8_romanian_ci,utf8_slovenian_ci,utf8_polish_ci,utf8_estonian_ci,utf8_spanish_ci,utf8_swedish_ci,utf8_turkish_ci,utf8_czech_ci,utf8_danish_ci,utf8_lithuanian_ci,utf8_slovak_ci,utf8_spanish2_ci,utf8_roman_ci,utf8_persian_ci,utf8_esperanto_ci,utf8_hungarian_ci,utf8_sinhala_ci,ucs2_general_ci,ucs2_bin,ucs2_unicode_ci,ucs2_icelandic_ci,ucs2_spanish_ci,ucs2_turkish_ci,ucs2_persian_ci,keybcs2_bin,cp852_general_ci,latin7_general_cs,utf8mb4_general_ci,utf8mb4_bin,utf8mb4_unicode_ci,utf8mb4_icelandic_ci,utf8mb4_latvian_ci,utf8mb4_romanian_ci,utf8mb4_slovenian_ci,utf8mb4_polish_ci,utf8mb4_estonian_ci,utf8mb4_spanish_ci,utf8mb4_swedish_ci,utf8mb4_turkish_ci,utf8mb4_czech_ci,utf8mb4_danish_ci,utf8mb4_lithuanian_ci,utf8mb4_slovak_ci,utf8mb4_spanish2_ci,utf8mb4_roman_ci,utf8mb4_persian_ci,utf8mb4_esperanto_ci,utf8mb4_hungarian_ci,utf8mb4_sinhala_ci,cp1251_bulgarian_ci,cp1251_general_ci,utf16_general_ci,utf16_bin,utf16_unicode_ci,utf16_icelandic_ci,utf16_romanian_ci,utf16_slovenian_ci,utf16_estonian_ci,utf16_spanish_ci,utf16_swedish_ci,utf16_turkish_ci,utf16_czech_ci,utf16_slovak_ci,utf16_spanish2_ci,utf16_roman_ci,utf16_sinhala_ci,cp1256_general_ci,cp1256_bin,utf32_general_ci,utf32_bin,utf32_unicode_ci,utf32_icelandic_ci,utf32_latvian_ci,utf32_romanian_ci,utf32_slovenian_ci,utf32_polish_ci,utf32_estonian_ci,utf32_spanish_ci,utf32_swedish_ci,utf32_turkish_ci,utf32_czech_ci,utf32_danish_ci,utf32_lithuanian_ci,utf32_slovak_ci,utf32_spanish2_ci,utf32_roman_ci,utf32_persian_ci,utf32_esperanto_ci,utf32_hungarian_ci,utf32_sinhala_ci,binary,geostd8_general_ci,cp932_japanese_ci,cp932_bin,eucjpms_japanese_ci,eucjpms_bin,utf8mb4_0900_ai_ci,utf8mb4_0900_as_ci,utf8mb4_0900_as_cs,utf8mb4_0900_bin,utf8mb4_croatian_ci,utf8mb4_cs_0900_ai_ci,utf8mb4_cs_0900_as_cs,utf8mb4_da_0900_ai_ci,utf8mb4_da_0900_as_cs,utf8mb4_de_pb_0900_ai_ci,utf8mb4_de_pb_0900_as_cs,utf8mb4_eo_0900_ai_ci,utf8mb4_eo_0900_as_cs,utf8mb4_es_0900_ai_ci,utf8mb4_es_0900_as_cs,utf8mb4_es_trad_0900_ai_ci,utf8mb4_es_trad_0900_as_cs,utf8mb4_et_0900_ai_ci,utf8mb4_et_0900_as_cs,utf8mb4_german2_ci,utf8mb4_hr_0900_ai_ci,utf8mb4_hr_0900_as_cs,utf8mb4_hu_0900_ai_ci,utf8mb4_hu_0900_as_cs,utf8mb4_is_0900_ai_ci,utf8mb4_is_0900_as_cs,utf8mb4_ja_0900_as_cs,utf8mb4_ja_0900_as_cs_ks,utf8mb4_la_0900_ai_ci,utf8mb4_la_0900_as_cs,utf8mb4_lt_0900_ai_ci,utf8mb4_lt_0900_as_cs,utf8mb4_lv_0900_ai_ci,utf8mb4_lv_0900_as_cs,utf8mb4_pl_0900_ai_ci,utf8mb4_pl_0900_as_cs,utf8mb4_ro_0900_ai_ci,utf8mb4_ro_0900_as_cs,utf8mb4_ru_0900_ai_ci,utf8mb4_ru_0900_as_cs,utf8mb4_sk_0900_ai_ci,utf8mb4_sk_0900_as_cs,utf8mb4_sl_0900_ai_ci,utf8mb4_sl_0900_as_cs,utf8mb4_sv_0900_ai_ci,utf8mb4_sv_0900_as_cs,utf8mb4_tr_0900_ai_ci,utf8mb4_tr_0900_as_cs,utf8mb4_unicode_520_ci,utf8mb4_vietnamese_ci,utf8mb4_vi_0900_ai_ci,utf8mb4_vi_0900_as_cs</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>string</DataType>
                        <Description>The collation of the connection character set.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>collation_connection</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>string</DataType>
                        <Description> </Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>collation_database</ParameterName>
                        <IsModifiable>false</IsModifiable>
                        <ParameterValue>utf8mb4</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>big5_chinese_ci,big5_bin,cp850_general_ci,cp850_bin,hp8_bin,latin1_german1_ci,latin1_swedish_ci,latin1_danish_ci,latin1_german2_ci,latin1_bin,latin1_general_ci,latin1_general_cs,latin1_spanish_ci,latin2_general_ci,swe7_bin,ascii_general_ci,ascii_bin,ujis_japanese_ci,ujis_bin,sjis_japanese_ci,sjis_bin,hebrew_general_ci,hebrew_bin,tis620_thai_ci,euckr_korean_ci,euckr_bin,gb2312_chinese_ci,greek_general_ci,cp1250_croatian_ci,cp1250_bin,gbk_chinese_ci,gbk_bin,latin5_turkish_ci,armscii8_general_ci,armscii8_bin,utf8_general_ci,utf8_bin,utf8_unicode_ci,utf8_icelandic_ci,utf8_latvian_ci,utf8_romanian_ci,utf8_slovenian_ci,utf8_polish_ci,utf8_estonian_ci,utf8_spanish_ci,utf8_swedish_ci,utf8_turkish_ci,utf8_czech_ci,utf8_danish_ci,utf8_lithuanian_ci,utf8_slovak_ci,utf8_spanish2_ci,utf8_roman_ci,utf8_persian_ci,utf8_esperanto_ci,utf8_hungarian_ci,utf8_sinhala_ci,ucs2_general_ci,ucs2_bin,ucs2_unicode_ci,ucs2_icelandic_ci,ucs2_spanish_ci,ucs2_turkish_ci,ucs2_persian_ci,keybcs2_bin,cp852_general_ci,latin7_general_cs,utf8mb4_0900_ai_ci,utf8mb4_general_ci,utf8mb4_bin,utf8mb4_unicode_ci,utf8mb4_icelandic_ci,utf8mb4_latvian_ci,utf8mb4_romanian_ci,utf8mb4_slovenian_ci,utf8mb4_polish_ci,utf8mb4_estonian_ci,utf8mb4_spanish_ci,utf8mb4_swedish_ci,utf8mb4_turkish_ci,utf8mb4_czech_ci,utf8mb4_danish_ci,utf8mb4_lithuanian_ci,utf8mb4_slovak_ci,utf8mb4_spanish2_ci,utf8mb4_roman_ci,utf8mb4_persian_ci,utf8mb4_esperanto_ci,utf8mb4_hungarian_ci,utf8mb4_sinhala_ci,cp1251_bulgarian_ci,cp1251_general_ci,utf16_general_ci,utf16_bin,utf16_unicode_ci,utf16_icelandic_ci,utf16_romanian_ci,utf16_slovenian_ci,utf16_estonian_ci,utf16_spanish_ci,utf16_swedish_ci,utf16_turkish_ci,utf16_czech_ci,utf16_slovak_ci,utf16_spanish2_ci,utf16_roman_ci,utf16_sinhala_ci,cp1256_general_ci,cp1256_bin,utf32_general_ci,utf32_bin,utf32_unicode_ci,utf32_icelandic_ci,utf32_latvian_ci,utf32_romanian_ci,utf32_slovenian_ci,utf32_polish_ci,utf32_estonian_ci,utf32_spanish_ci,utf32_swedish_ci,utf32_turkish_ci,utf32_czech_ci,utf32_danish_ci,utf32_lithuanian_ci,utf32_slovak_ci,utf32_spanish2_ci,utf32_roman_ci,utf32_persian_ci,utf32_esperanto_ci,utf32_hungarian_ci,utf32_sinhala_ci,binary,geostd8_general_ci,cp932_japanese_ci,cp932_bin,eucjpms_japanese_ci,eucjpms_bin,utf8mb4_0900_as_cs,utf8mb4_0900_as_ci,utf8mb4_0900_bin,utf8mb4_croatian_ci,utf8mb4_cs_0900_ai_ci,utf8mb4_cs_0900_as_cs,utf8mb4_da_0900_ai_ci,utf8mb4_da_0900_as_cs,utf8mb4_de_pb_0900_ai_ci,utf8mb4_de_pb_0900_as_cs,utf8mb4_eo_0900_ai_ci,utf8mb4_eo_0900_as_cs,utf8mb4_es_0900_ai_ci,utf8mb4_es_0900_as_cs,utf8mb4_es_trad_0900_ai_ci,utf8mb4_es_trad_0900_as_cs,utf8mb4_et_0900_ai_ci,utf8mb4_et_0900_as_cs,utf8mb4_german2_ci,utf8mb4_hr_0900_ai_ci,utf8mb4_hr_0900_as_cs,utf8mb4_hu_0900_ai_ci,utf8mb4_hu_0900_as_cs,utf8mb4_is_0900_ai_ci,utf8mb4_is_0900_as_cs,utf8mb4_ja_0900_as_cs,utf8mb4_ja_0900_as_cs_ks,utf8mb4_la_0900_ai_ci,utf8mb4_la_0900_as_cs,utf8mb4_lt_0900_ai_ci,utf8mb4_lt_0900_as_cs,utf8mb4_lv_0900_ai_ci,utf8mb4_lv_0900_as_cs,utf8mb4_pl_0900_ai_ci,utf8mb4_pl_0900_as_cs,utf8mb4_ro_0900_ai_ci,utf8mb4_ro_0900_as_cs,utf8mb4_ru_0900_ai_ci,utf8mb4_ru_0900_as_cs,utf8mb4_sk_0900_ai_ci,utf8mb4_sk_0900_as_cs,utf8mb4_sl_0900_ai_ci,utf8mb4_sl_0900_as_cs,utf8mb4_sv_0900_ai_ci,utf8mb4_sv_0900_as_cs,utf8mb4_tr_0900_ai_ci,utf8mb4_tr_0900_as_cs,utf8mb4_unicode_520_ci,utf8mb4_vietnamese_ci,utf8mb4_vi_0900_ai_ci,utf8mb4_vi_0900_as_cs</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>string</DataType>
                        <Description>The server's default collation.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>collation_server</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0-2</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>integer</DataType>
                        <Description>The transaction completion type (0 - default, 1 - chain, 2 - release)</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>completion_type</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0-2</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>integer</DataType>
                        <Description>Allows INSERT and SELECT statements to run concurrently for MyISAM tables that have no free blocks in the middle of the data file.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>concurrent_insert</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>2-31536000</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>integer</DataType>
                        <Description>The number of seconds that the MySQLd  server waits for a connect packet before responding with Bad handshake.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>connect_timeout</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0,1</AllowedValues>
                        <ApplyType>static</ApplyType>
                        <DataType>boolean</DataType>
                        <Description>Write a core file if mysqld dies.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>core-file</ParameterName>
                        <IsModifiable>false</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0-4294967295</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>integer</DataType>
                        <Description>Abort a recursive common table expression if it does more than this number of iterations.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>cte_max_recursion_depth</ParameterName>
                        <IsModifiable>true</IsModifiable>
                        <ParameterValue>1000</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <ApplyType>static</ApplyType>
                        <DataType>string</DataType>
                        <Description>MySQL data directory</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>system</Source>
                        <ParameterName>datadir</ParameterName>
                        <IsModifiable>false</IsModifiable>
                        <ParameterValue>/rdsdbdata/db/</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>mysql_native_password,sha256_password,caching_sha2_password</AllowedValues>
                        <ApplyType>static</ApplyType>
                        <DataType>string</DataType>
                        <Description>The default authentication plugin</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>default_authentication_plugin</ParameterName>
                        <IsModifiable>false</IsModifiable>
                        <ParameterValue>mysql_native_password</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>utf8mb4_0900_ai_ci,utf8mb4_general_ci</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>string</DataType>
                        <Description>Controls default collation for utf8mb4 while replicating implicit utf8mb4 collations.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>system</Source>
                        <ParameterName>default_collation_for_utf8mb4</ParameterName>
                        <IsModifiable>false</IsModifiable>
                        <ParameterValue>utf8mb4_0900_ai_ci</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0-65535</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>integer</DataType>
                        <Description>Defines the global automatic password expiration policy.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>system</Source>
                        <ParameterName>default_password_lifetime</ParameterName>
                        <IsModifiable>true</IsModifiable>
                        <ParameterValue>0</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>InnoDB,MRG_MYISAM,BLACKHOLE,CSV,MEMORY,FEDERATED,ARCHIVE,MyISAM</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>string</DataType>
                        <Description>The default storage engine (table type).</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>system</Source>
                        <ParameterName>default_storage_engine</ParameterName>
                        <IsModifiable>false</IsModifiable>
                        <ParameterValue>InnoDB</ParameterValue>
                      </Parameter>
                      <Parameter>
                        <ApplyType>static</ApplyType>
                        <DataType>string</DataType>
                        <Description>Server current time zone</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>default_time_zone</ParameterName>
                        <IsModifiable>false</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>string</DataType>
                        <Description>The default storage engine for TEMPORARY tables.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>default_tmp_storage_engine</ParameterName>
                        <IsModifiable>false</IsModifiable>
                      </Parameter>
                      <Parameter>
                        <AllowedValues>0-7</AllowedValues>
                        <ApplyType>dynamic</ApplyType>
                        <DataType>integer</DataType>
                        <Description>The default mode value to use for the WEEK() function.</Description>
                        <ApplyMethod>pending-reboot</ApplyMethod>
                        <Source>engine-default</Source>
                        <ParameterName>default_week_format</ParameterName>
                        <IsModifiable>true</IsModifiable>
                      </Parameter>
                    </Parameters>
                  </DescribeDBParametersResult>
                  <ResponseMetadata>
                    <RequestId>00000000-0000-4000-8000-000000000003</RequestId>
                  </ResponseMetadata>
                </DescribeDBParametersResponse>
                """
            ),
        )
    )
