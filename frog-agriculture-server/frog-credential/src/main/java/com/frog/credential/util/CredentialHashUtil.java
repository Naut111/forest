package com.frog.credential.util;

import com.frog.credential.domain.Credential;
import java.io.*;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.security.MessageDigest;
import java.text.SimpleDateFormat;

/**
 * 凭证哈希工具类
 *
 * @author frog
 */
public class CredentialHashUtil
{
    /**
     * 计算文件 SHA-256
     */
    public static String hashFile(InputStream inputStream) throws Exception
    {
        MessageDigest digest = MessageDigest.getInstance("SHA-256");
        byte[] buffer = new byte[8192];
        int read;
        while ((read = inputStream.read(buffer)) != -1)
        {
            digest.update(buffer, 0, read);
        }
        return bytesToHex(digest.digest());
    }

    /**
     * 统一构造凭证哈希内容（add 和 verify 必须共用此方法）
     */
    private static final SimpleDateFormat DATE_FORMAT = new SimpleDateFormat("yyyy-MM-dd");

    public static String buildHashContent(Credential credential)
    {
        String dateStr = "";
        if (credential.getCredentialDate() != null)
        {
            synchronized (DATE_FORMAT) {
                dateStr = DATE_FORMAT.format(credential.getCredentialDate());
            }
        }
        return (credential.getTitle() != null ? credential.getTitle() : "")
                + "|" + (credential.getCredentialType() != null ? credential.getCredentialType() : "")
                + "|" + (credential.getCredentialSubtype() != null ? credential.getCredentialSubtype() : "")
                + "|" + dateStr
                + "|" + (credential.getAmount() != null ? credential.getAmount().setScale(2, RoundingMode.HALF_UP).toPlainString() : "")
                + "|" + (credential.getCounterparty() != null ? credential.getCounterparty() : "");
    }

    /**
     * 计算凭证链哈希: SHA-256(content + prevHash)
     */
    public static String hashCredential(String content, String prevHash) throws Exception
    {
        MessageDigest digest = MessageDigest.getInstance("SHA-256");
        digest.update(content.getBytes("UTF-8"));
        if (prevHash != null && !prevHash.isEmpty())
        {
            digest.update(prevHash.getBytes("UTF-8"));
        }
        return bytesToHex(digest.digest());
    }

    /**
     * 验证凭证链完整性
     */
    public static boolean verifyChain(String content, String prevHash, String expectedHash) throws Exception
    {
        String computed = hashCredential(content, prevHash);
        return computed.equals(expectedHash);
    }

    private static String bytesToHex(byte[] bytes)
    {
        StringBuilder sb = new StringBuilder();
        for (byte b : bytes)
        {
            sb.append(String.format("%02x", b));
        }
        return sb.toString();
    }
}
